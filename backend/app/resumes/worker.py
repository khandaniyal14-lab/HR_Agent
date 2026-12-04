import logging
from datetime import datetime, timedelta, timezone
from time import perf_counter

from sqlalchemy import and_, or_
from sqlalchemy.orm import Session

from app.applications.models import Application
from app.candidates.models import Candidate
from app.communication.models import CandidateCommunication
from app.communication.service import send_application_received_email
from app.core.database import SessionLocal
from app.core.pipeline_log import pipeline_log
from app.matching.models import CandidateScore
from app.agents.matching.service import run_matching_agent
from app.agents.resume.service import run_resume_agent
from app.jobs.models import Job
from app.resumes.service import create_candidate_from_resume

logger = logging.getLogger(__name__)

RESUME_BATCH_SIZE = 1
ACKNOWLEDGMENT_BATCH_SIZE = 1
MAX_PROCESSING_ATTEMPTS = 2
STALE_PROCESSING_AFTER = timedelta(minutes=15)


def _utcnow():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def _claim_pending_applications(
    db: Session,
    batch_size: int = RESUME_BATCH_SIZE,
    exclude_ids: tuple[int, ...] | list[int] = (),
):
    stale_before = _utcnow() - STALE_PROCESSING_AFTER
    query = db.query(Application).filter(
            Application.attachment_path.isnot(None),
            or_(
                Application.processing_attempts.is_(None),
                Application.processing_attempts < MAX_PROCESSING_ATTEMPTS,
            ),
            or_(
                Application.status == "PENDING",
                (
                    (Application.status == "PROCESSING")
                    & (
                        Application.processing_started_at.is_(None)
                        | (Application.processing_started_at <= stale_before)
                    )
                ),
            ),
        )
    if exclude_ids:
        query = query.filter(Application.id.notin_(list(exclude_ids)))
    applications = (
        query
        .order_by(Application.created_at, Application.id)
        .limit(batch_size)
        .with_for_update(skip_locked=True)
        .all()
    )

    claimed_at = _utcnow()
    for application in applications:
        application.status = "PROCESSING"
        application.processing_started_at = claimed_at
    if applications:
        db.commit()
    return [application.id for application in applications]


def _count_pending_applications(db: Session):
    stale_before = _utcnow() - STALE_PROCESSING_AFTER
    return (
        db.query(Application)
        .filter(
            Application.attachment_path.isnot(None),
            or_(
                Application.processing_attempts.is_(None),
                Application.processing_attempts < MAX_PROCESSING_ATTEMPTS,
            ),
            or_(
                Application.status == "PENDING",
                (
                    (Application.status == "PROCESSING")
                    & (
                        Application.processing_started_at.is_(None)
                        | (Application.processing_started_at <= stale_before)
                    )
                ),
            ),
        )
        .count()
    )


def _reset_application_for_retry(db: Session, application_id: int):
    db.rollback()
    application = db.get(Application, application_id)
    if application and application.status == "PROCESSING":
        application.processing_attempts = (application.processing_attempts or 0) + 1
        application.processing_started_at = None
        if application.processing_attempts >= MAX_PROCESSING_ATTEMPTS:
            application.status = "FAILED"
        else:
            application.status = "PENDING"
        db.commit()


def _send_acknowledgment_safely(db: Session, candidate: Candidate):
    try:
        send_application_received_email(db, candidate)
    except Exception:
        logger.exception(
            "Application acknowledgment will be retried",
            extra={
                "candidate_id": candidate.id,
                "application_id": candidate.application_id,
            },
        )


def _process_candidate_acknowledgments(db: Session):
    candidates = (
        db.query(Candidate)
        .join(Application, Application.id == Candidate.application_id)
        .join(
            CandidateCommunication,
            and_(
                CandidateCommunication.candidate_id == Candidate.id,
                CandidateCommunication.type == "APPLICATION_RECEIVED",
                or_(
                    CandidateCommunication.status.is_(None),
                    CandidateCommunication.status != "DUPLICATE",
                ),
            ),
            isouter=True,
        )
        .filter(
            Application.status == "PROCESSED",
            or_(
                CandidateCommunication.id.is_(None),
                CandidateCommunication.status.in_(("PENDING", "SENDING")),
            ),
        )
        .order_by(CandidateCommunication.created_at, Candidate.id)
        .limit(ACKNOWLEDGMENT_BATCH_SIZE)
        .with_for_update(
            skip_locked=True,
            of=Candidate,
        )
        .all()
    )

    for candidate in candidates:
        _send_acknowledgment_safely(db, candidate)


def _process_application(db: Session, application_id: int):
    try:
        application = db.get(Application, application_id)
        if application is None:
            return

        candidate = (
            db.query(Candidate)
            .filter(Candidate.application_id == application.id)
            .first()
        )
        if candidate is None:
            candidate = create_candidate_from_resume(db, application)
            logger.info(
                "Candidate created from resume",
                extra={
                    "application_id": application.id,
                    "candidate_id": candidate.id,
                },
            )
        else:
            application.status = "PROCESSED"
            application.processing_started_at = None
            db.commit()
            logger.info(
                "Existing candidate reused for application",
                extra={
                    "application_id": application.id,
                    "candidate_id": candidate.id,
                },
            )

        _send_acknowledgment_safely(db, candidate)
    except Exception:
        _reset_application_for_retry(db, application_id)
        logger.exception(
            "Resume processing failed; application returned to pending",
            extra={"application_id": application_id},
        )


def _process_scored_application(db: Session, application_id: int):
    try:
        application = db.get(Application, application_id)
        if application is None:
            return False

        resume_state = run_resume_agent(db, application.id)
        candidate = db.get(Candidate, resume_state.get("candidate_id"))
        if candidate is None:
            raise ValueError(f"Resume agent did not create a candidate for application {application.id}")
        pipeline_log(f"Resume agent extracted application {application.id}.")
        job = db.get(Job, application.job_id)
        if job is None:
            raise ValueError(f"Application {application.id} has no job")
        run_matching_agent(db, candidate, job)
        pipeline_log(f"Matching agent scored application {application.id}.")
        score = (
            db.query(CandidateScore)
            .filter(
                CandidateScore.candidate_id == candidate.id,
                CandidateScore.job_id == application.job_id,
            )
            .order_by(CandidateScore.id.desc())
            .first()
        )
        score_text = "0"
        if score is not None:
            number = float(score.score or 0)
            score_text = str(int(number)) if number.is_integer() else f"{number:.1f}"
        pipeline_log(
            f"Ranked application {application.id} — {score_text} for job {application.job_id}."
        )
        logger.info(
            "Candidate parsed and scored",
            extra={
                "application_id": application.id,
                "candidate_id": candidate.id,
            },
        )
        _send_acknowledgment_safely(db, candidate)
        return True
    except Exception:
        _reset_application_for_retry(db, application_id)
        logger.exception(
            "Resume processing failed; application returned to the queue",
            extra={"application_id": application_id},
        )
        return False


def drain_pending_applications():
    started_at = perf_counter()
    processed = 0
    deferred: list[int] = []
    count_db = SessionLocal()
    try:
        waiting = _count_pending_applications(count_db)
    finally:
        count_db.close()
    if waiting == 0:
        pipeline_log("No applications to process.")
    elif waiting == 1:
        pipeline_log("Processing 1 application.")
    else:
        pipeline_log(f"Processing {waiting} applications.")
    while True:
        db: Session = SessionLocal()
        try:
            application_ids = _claim_pending_applications(db, exclude_ids=deferred)
            if not application_ids:
                if processed:
                    pipeline_log(
                        "Created 1 candidate."
                        if processed == 1
                        else f"Created {processed} candidates."
                    )
                logger.info(
                    "Applicant queue empty",
                    extra={
                        "processed": processed,
                        "deferred": len(deferred),
                        "duration_seconds": round(perf_counter() - started_at, 3),
                    },
                )
                return

            logger.info(
                "Claimed pending resume batch",
                extra={
                    "batch_size": len(application_ids),
                    "application_ids": application_ids,
                },
            )
            if not _process_scored_application(db, application_ids[0]):
                deferred.append(application_ids[0])
                continue
            processed += 1
        except Exception:
            db.rollback()
            logger.exception("Applicant pipeline failed")
            raise
        finally:
            db.close()


def process_pending_resumes():
    started_at = perf_counter()
    db: Session = SessionLocal()
    application_ids = []
    try:
        _process_candidate_acknowledgments(db)
        application_ids = _claim_pending_applications(db)
        logger.info(
            "Claimed pending resume batch",
            extra={
                "batch_size": len(application_ids),
                "application_ids": application_ids,
            },
        )

        for application_id in application_ids:
            _process_application(db, application_id)
    except Exception:
        db.rollback()
        logger.exception("Resume worker batch failed")
        raise
    finally:
        db.close()
        logger.info(
            "Resume worker batch finished",
            extra={
                "batch_size": len(application_ids),
                "application_ids": application_ids,
                "duration_seconds": round(perf_counter() - started_at, 3),
            },
        )
