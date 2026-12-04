import logging
from time import perf_counter

from sqlalchemy import and_

from app.applications.models import Application
from app.candidates.models import Candidate
from app.core.database import SessionLocal
from app.jobs.models import Job
from app.matching.models import CandidateScore
from app.agents.matching.service import run_matching_agent

logger = logging.getLogger(__name__)
MATCHING_BATCH_SIZE = 1


def _next_unscored_candidate(db):
    return (
        db.query(Candidate, Job)
        .join(Application, Application.id == Candidate.application_id)
        .join(Job, Job.id == Application.job_id)
        .outerjoin(
            CandidateScore,
            and_(
                CandidateScore.candidate_id == Candidate.id,
                CandidateScore.job_id == Job.id,
            ),
        )
        .filter(CandidateScore.id.is_(None))
        .order_by(Candidate.id)
        .with_for_update(
            skip_locked=True,
            of=Candidate,
        )
        .first()
    )


def process_candidates():
    started_at = perf_counter()
    db = SessionLocal()
    matched_candidate_ids = []
    try:
        for _ in range(MATCHING_BATCH_SIZE):
            row = _next_unscored_candidate(db)
            if row is None:
                break

            candidate, job = row
            candidate_id = candidate.id
            job_id = job.id
            try:
                run_matching_agent(db, candidate, job)
                matched_candidate_ids.append(candidate_id)
                logger.info(
                    "Candidate matched to job",
                    extra={
                        "candidate_id": candidate_id,
                        "job_id": job_id,
                    },
                )
            except Exception:
                db.rollback()
                logger.exception(
                    "Candidate matching failed; score will be retried",
                    extra={
                        "candidate_id": candidate_id,
                        "job_id": job_id,
                    },
                )
                break

        logger.info(
            "Candidate matching batch finished",
            extra={
                "batch_size": len(matched_candidate_ids),
                "candidate_ids": matched_candidate_ids,
                "duration_seconds": round(perf_counter() - started_at, 3),
            },
        )
    except Exception:
        db.rollback()
        logger.exception("Candidate matching worker batch failed")
        raise
    finally:
        db.close()
