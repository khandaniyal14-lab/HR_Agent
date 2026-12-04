import logging
from time import perf_counter

from app.agents.email.service import run_email_agent
from app.core.database import SessionLocal

logger = logging.getLogger(__name__)


def process_email_inbox():
    from app.resumes.worker import drain_pending_applications

    started_at = perf_counter()
    db = SessionLocal()
    ingest_error = None
    try:
        run_email_agent(db)
    except Exception as error:
        ingest_error = error
        logger.exception("Gmail ingestion job failed")
    finally:
        db.close()
        logger.info(
            "Gmail ingestion job finished",
            extra={
                "duration_seconds": round(perf_counter() - started_at, 3),
            },
        )

    drain_pending_applications()
    if ingest_error:
        raise ingest_error
