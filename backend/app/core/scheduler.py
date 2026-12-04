import logging
import threading
import time
from datetime import datetime

from apscheduler.executors.pool import ThreadPoolExecutor
from apscheduler.schedulers.background import BackgroundScheduler
from sqlalchemy import text

from app.core.database import engine

logger = logging.getLogger(__name__)

SCHEDULER_LOCK_ID = 741_903_261
LEADER_RETRY_SECONDS = 5
JOB_INTERVAL_SECONDS = 120


def _new_scheduler():
    return BackgroundScheduler(
        executors={"default": ThreadPoolExecutor(max_workers=2)},
        job_defaults={
            "coalesce": True,
            "max_instances": 1,
            "misfire_grace_time": 60,
        },
    )


scheduler = _new_scheduler()
_stop_event = threading.Event()
_leader_thread = None
_lock_connection = None


def _run_job(job_name, function):
    started_at = time.perf_counter()
    logger.info("Scheduled job started", extra={"job_name": job_name})
    try:
        result = function()
    except Exception:
        logger.exception(
            "Scheduled job failed",
            extra={
                "job_name": job_name,
                "duration_seconds": round(time.perf_counter() - started_at, 3),
            },
        )
        raise

    logger.info(
        "Scheduled job finished",
        extra={
            "job_name": job_name,
            "duration_seconds": round(time.perf_counter() - started_at, 3),
        },
    )
    return result


def _register_jobs():
    from app.email.worker import process_email_inbox

    scheduler.add_job(
        _run_job,
        "interval",
        seconds=JOB_INTERVAL_SECONDS,
        args=("recruiting_cycle", process_email_inbox),
        id="recruiting_cycle",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
        misfire_grace_time=None,
        next_run_time=datetime.now(),
    )


def _release_lock():
    global _lock_connection
    connection = _lock_connection
    _lock_connection = None
    if connection is None:
        return

    try:
        connection.execute(
            text("SELECT pg_advisory_unlock(:lock_id)"),
            {"lock_id": SCHEDULER_LOCK_ID},
        )
        connection.commit()
    except Exception:
        logger.exception("Failed to release PostgreSQL scheduler lock")
    finally:
        connection.close()


def _scheduler_lock_is_held():
    """Read the session lock without acquiring or releasing it.

    pg_try_advisory_lock is reentrant, so a check that locks and then unlocks
    can drop the only lock this process holds and let a second process start
    the same jobs.
    """
    if _lock_connection is None:
        return False

    held = _lock_connection.execute(
        text(
            """
            SELECT EXISTS (
                SELECT 1
                FROM pg_locks
                WHERE locktype = 'advisory'
                  AND granted
                  AND pid = pg_backend_pid()
                  AND objsubid = 1
                  AND classid = CAST(
                      (CAST(:lock_id AS bigint) >> 32) AS integer
                  )
                  AND objid = CAST(
                      (CAST(:lock_id AS bigint) & 4294967295) AS oid
                  )
            )
            """
        ),
        {"lock_id": SCHEDULER_LOCK_ID},
    ).scalar()
    _lock_connection.commit()
    return bool(held)


def _try_become_scheduler_leader():
    global _lock_connection
    connection = engine.connect()
    try:
        if connection.dialect.name != "postgresql":
            raise RuntimeError(
                "The scheduler singleton requires PostgreSQL advisory locks"
            )

        acquired = connection.execute(
            text("SELECT pg_try_advisory_lock(:lock_id)"),
            {"lock_id": SCHEDULER_LOCK_ID},
        ).scalar()
        connection.commit()
        if not acquired:
            connection.close()
            return False

        _lock_connection = connection
        _register_jobs()
        logger.info(
            "This process acquired the scheduler leader lock",
            extra={"scheduler_lock_id": SCHEDULER_LOCK_ID},
        )
        if scheduler.running:
            scheduler.resume()
        else:
            scheduler.start()
        return True
    except Exception:
        if _lock_connection is connection:
            _lock_connection = None
        connection.close()
        raise


def _leader_election_loop():
    while not _stop_event.is_set():
        if scheduler.running and _lock_connection is not None:
            try:
                lock_is_held = _scheduler_lock_is_held()
            except Exception:
                logger.exception("Could not verify scheduler leader lock")
                lock_is_held = False

            if not lock_is_held:
                logger.error(
                    "Scheduler leader lock was lost; pausing scheduled work"
                )
                scheduler.pause()
                _release_lock()

        if _lock_connection is None:
            try:
                _try_become_scheduler_leader()
            except Exception:
                logger.exception("Could not start the scheduled workers")
        _stop_event.wait(LEADER_RETRY_SECONDS)


def start_scheduler():
    global _leader_thread
    if _leader_thread and _leader_thread.is_alive():
        return

    _stop_event.clear()
    _leader_thread = threading.Thread(
        target=_leader_election_loop,
        name="scheduler-leader-election",
        daemon=True,
    )
    _leader_thread.start()


def stop_scheduler():
    global _leader_thread, scheduler
    _stop_event.set()
    if _leader_thread and _leader_thread.is_alive():
        _leader_thread.join()

    if scheduler.running:
        scheduler.shutdown(wait=True)
    _release_lock()
    scheduler = _new_scheduler()
    _leader_thread = None
