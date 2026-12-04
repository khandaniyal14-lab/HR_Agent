from sqlalchemy import func
from sqlalchemy.orm import Session

from app.applications.models import Application
from app.candidates.models import Candidate
from app.jobs.models import Job
from app.matching.models import CandidateScore

PAGE_CAP = 100
FAILED_PAGE = 25


def get_dashboard_data(db: Session):
    return {
        "total_jobs": db.query(func.count(Job.id)).scalar() or 0,
        "open_jobs": db.query(func.count(Job.id)).filter(Job.status == "OPEN").scalar() or 0,
        "total_applications": db.query(func.count(Application.id)).scalar() or 0,
        "pending_applications": (
            db.query(func.count(Application.id))
            .filter(Application.status == "PENDING")
            .scalar()
            or 0
        ),
        "processed_applications": (
            db.query(func.count(Application.id))
            .filter(Application.status == "PROCESSED")
            .scalar()
            or 0
        ),
        "total_candidates": db.query(func.count(Candidate.id)).scalar() or 0,
        "total_scores": db.query(func.count(CandidateScore.id)).scalar() or 0,
    }


def _pipeline_status(application, score):
    if application.status == "FAILED":
        return "Failed"
    if score is not None:
        return "Ranked"
    if application.status == "PROCESSING":
        return "Processing"
    return "Saved"


def _candidate_payload(candidate, score):
    return {
        "candidate_id": candidate.id,
        "name": candidate.name,
        "email": candidate.email,
        "score": score.score,
        "reason": score.reason,
        "strengths": score.strengths,
        "weaknesses": score.weaknesses,
        "phone": candidate.phone,
        "skills": candidate.skills,
        "projects": candidate.projects,
        "experience": candidate.experience,
    }


def _pipeline_payload(application, candidate, score):
    return {
        "application_id": application.id,
        "subject": application.subject,
        "sender_email": application.sender_email,
        "candidate_id": candidate.id if candidate else None,
        "name": candidate.name if candidate else None,
        "pipeline_status": _pipeline_status(application, score),
        "score": score.score if score else None,
    }


def _scores_for(db: Session, job_id: int, candidate_ids: list[int]):
    if not candidate_ids:
        return {}
    scores = {}
    rows = (
        db.query(CandidateScore)
        .filter(
            CandidateScore.job_id == job_id,
            CandidateScore.candidate_id.in_(candidate_ids),
        )
        .all()
    )
    for score in rows:
        current = scores.get(score.candidate_id)
        if current is None or (score.score or 0) >= (current.score or 0):
            scores[score.candidate_id] = score
    return scores


def _job_lists(db: Session, job: Job, pipeline_limit: int, candidate_limit: int, pipeline_offset: int, candidate_offset: int):
    pipeline_total = (
        db.query(func.count(Application.id))
        .filter(Application.job_id == job.id)
        .scalar()
        or 0
    )
    active_applications = (
        db.query(func.count(Application.id))
        .filter(
            Application.job_id == job.id,
            Application.status.in_(("PENDING", "PROCESSING")),
        )
        .scalar()
        or 0
    )
    applications = (
        db.query(Application)
        .filter(Application.job_id == job.id)
        .order_by(Application.created_at.desc(), Application.id.desc())
        .offset(pipeline_offset)
        .limit(pipeline_limit)
        .all()
    )
    shown_ids = [application.id for application in applications]
    failed_query = db.query(Application).filter(
        Application.job_id == job.id,
        Application.status == "FAILED",
    )
    if shown_ids:
        failed_query = failed_query.filter(Application.id.notin_(shown_ids))
    failed_extra = (
        failed_query.order_by(Application.created_at.desc(), Application.id.desc())
        .limit(FAILED_PAGE)
        .all()
    )
    shown = applications + failed_extra
    candidates_by_application = {}
    application_ids = [application.id for application in shown]
    if application_ids:
        for candidate in (
            db.query(Candidate)
            .filter(Candidate.application_id.in_(application_ids))
            .all()
        ):
            candidates_by_application[candidate.application_id] = candidate
    scores_by_candidate = _scores_for(
        db,
        job.id,
        [candidate.id for candidate in candidates_by_application.values()],
    )
    pipeline = []
    for application in shown:
        candidate = candidates_by_application.get(application.id)
        score = scores_by_candidate.get(candidate.id) if candidate else None
        pipeline.append(_pipeline_payload(application, candidate, score))

    candidate_total = (
        db.query(func.count(CandidateScore.id))
        .filter(CandidateScore.job_id == job.id)
        .scalar()
        or 0
    )
    ranked_rows = (
        db.query(CandidateScore, Candidate)
        .join(Candidate, Candidate.id == CandidateScore.candidate_id)
        .filter(CandidateScore.job_id == job.id)
        .order_by(CandidateScore.score.desc(), CandidateScore.id.desc())
        .offset(candidate_offset)
        .limit(candidate_limit)
        .all()
    )
    candidates = [
        _candidate_payload(candidate, score)
        for score, candidate in ranked_rows
    ]
    return {
        "id": job.id,
        "title": job.title,
        "status": job.status,
        "candidate_total": candidate_total,
        "pipeline_total": pipeline_total,
        "active_applications": active_applications,
        "candidates": candidates,
        "pipeline": pipeline,
    }


def get_dashboard_jobs(
    db: Session,
    pipeline_limit: int = 25,
    candidate_limit: int = 25,
    pipeline_offset: int = 0,
    candidate_offset: int = 0,
    focus_job_id: int | None = None,
):
    pipeline_limit = max(1, min(pipeline_limit, PAGE_CAP))
    candidate_limit = max(1, min(candidate_limit, PAGE_CAP))
    jobs = db.query(Job).order_by(Job.created_at.desc(), Job.id.desc()).all()
    data = []
    for job in jobs:
        if focus_job_id is None or job.id == focus_job_id:
            job_pipeline_limit = pipeline_limit
            job_candidate_limit = candidate_limit
            job_pipeline_offset = pipeline_offset
            job_candidate_offset = candidate_offset
        else:
            job_pipeline_limit = min(25, pipeline_limit)
            job_candidate_limit = min(25, candidate_limit)
            job_pipeline_offset = 0
            job_candidate_offset = 0
        data.append(
            _job_lists(
                db,
                job,
                job_pipeline_limit,
                job_candidate_limit,
                job_pipeline_offset,
                job_candidate_offset,
            )
        )
    return data
