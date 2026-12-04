from datetime import datetime, timedelta, timezone

from fastapi import HTTPException

from app.jobs.models import Job
from app.shared.file_storage import delete_resume_file
from app.applications.models import Application
from app.candidates.models import Candidate
from app.matching.models import CandidateScore
from app.communication.models import CandidateCommunication


STALE_PROCESSING_AFTER = timedelta(minutes=15)


def _utcnow():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def delete_job_data(
    db,
    job_id: int
):

    job = (
        db.query(Job)
        .filter(Job.id == job_id)
        .with_for_update()
        .first()
    )

    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    applications = (
        db.query(Application)
        .filter(Application.job_id == job_id)
        .with_for_update()
        .all()
    )

    stale_before = _utcnow() - STALE_PROCESSING_AFTER
    scoring = [
        application
        for application in applications
        if application.status == "PROCESSING"
        and application.processing_started_at is not None
        and application.processing_started_at > stale_before
    ]
    if scoring:
        raise HTTPException(
            status_code=409,
            detail="A resume for this role is still being scored. Try deleting it again in a moment.",
        )

    file_paths = [
        application.attachment_path
        for application in applications
        if application.attachment_path
    ]

    for application in applications:
        candidate = (
            db.query(Candidate)
            .filter(Candidate.application_id == application.id)
            .first()
        )
        if candidate is not None:
            db.query(CandidateScore).filter(
                CandidateScore.candidate_id == candidate.id
            ).delete(synchronize_session=False)
            db.query(CandidateCommunication).filter(
                CandidateCommunication.candidate_id == candidate.id
            ).delete(synchronize_session=False)
            db.delete(candidate)
        db.delete(application)

    db.delete(job)
    db.commit()

    for file_path in file_paths:
        delete_resume_file(file_path)

    return {
        "message": "Job data deleted successfully"
    }
