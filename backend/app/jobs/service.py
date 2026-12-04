import uuid
from pathlib import Path

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.applications.models import Application
from app.shared.file_storage import MAX_RESUME_BYTES, save_resume_file

from .models import Job
from . import repository

ALLOWED_RESUME_TYPES = {".pdf", ".docx"}

from app.agents.audit.service import run_audit_agent
from app.communication.service import send_rejection_email

def create_job(
    db: Session,
    data
):

    job = Job(
        title=data.title,
        description=data.description,
        requirements=data.requirements
    )


    return repository.create_job(
        db,
        job
    )



def get_jobs(
    db: Session
):

    return repository.get_jobs(db)



def get_job(
    db: Session,
    job_id:int
):

    return repository.get_job_by_id(
        db,
        job_id
    )



def update_job(
    db: Session,
    job_id:int,
    data
):

    job = repository.get_job_by_id(
        db,
        job_id
    )


    if not job:
        return None


    return repository.update_job(
        db,
        job,
        data.model_dump(
            exclude_none=True
        )
    )



def delete_job(
    db: Session,
    job_id:int
):

    from app.cleanup.service import delete_job_data

    delete_job_data(db, job_id)
    return True



from app.jobs.models import Job

from app.applications.models import Application

from app.candidates.models import Candidate

def close_job(
    db,
    job_id: int
):

    job = (
        db.query(Job)
        .filter(
            Job.id == job_id
        )
        .first()
    )


    if not job:

        raise Exception(
            "Job not found"
        )


    applications = (
        db.query(Application)
        .filter(
            Application.job_id == job.id
        )
        .all()
    )


    rejected_count = 0


    for application in applications:


        candidate = (
            db.query(Candidate)
            .filter(
                Candidate.application_id == application.id
            )
            .first()
        )


        if not candidate:

            continue


        if candidate.status == "HIRED":

            continue


        if send_rejection_email(db, candidate):

            rejected_count += 1


        candidate.status = "REJECTED"



    job.status = "CLOSED"
    

    

    db.commit()

    run_audit_agent(
    
        db,
        job.id,
        None
    )

    return {

        "message": "Job closed successfully",

        "rejected_candidates": rejected_count

    }


def save_manual_resume(db: Session, job_id: int, filename: str, data: bytes):
    job = repository.get_job_by_id(db, job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")

    safe_name = Path(filename or "").name
    extension = Path(safe_name).suffix.lower()
    if extension not in ALLOWED_RESUME_TYPES:
        raise HTTPException(status_code=400, detail="Upload a PDF or DOCX resume")
    if not data or len(data) > MAX_RESUME_BYTES:
        raise HTTPException(status_code=400, detail="Resume must be under 10 MB")

    application = Application(
        job_id=job.id,
        sender_email="Uploaded manually",
        subject=safe_name,
        message_id=f"manual-{uuid.uuid4()}",
        status="PENDING",
        processing_attempts=0,
    )
    db.add(application)
    db.commit()
    db.refresh(application)

    try:
        saved_path = save_resume_file(application.id, safe_name, data)
    except Exception:
        db.delete(application)
        db.commit()
        raise HTTPException(status_code=500, detail="Could not store the resume")

    application.attachment_path = saved_path
    db.commit()
    return {
        "application_id": application.id,
        "status": application.status,
        "subject": application.subject,
    }