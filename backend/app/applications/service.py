from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.shared.file_storage import ensure_resume_inside_storage

from .models import Application
from . import repository



def create_application(
    db,
    data
):

    if data.attachment_path:
        try:
            ensure_resume_inside_storage(data.attachment_path)
        except ValueError:
            raise HTTPException(status_code=400, detail="Resume path is not allowed")

    application = Application(

        job_id=data.job_id,

        sender_email=data.sender_email,

        subject=data.subject,

        body=data.body,

        attachment_path=data.attachment_path,

        message_id=data.message_id

    )


    return repository.create_application(
        db,
        application
    )



def get_applications(
    db:Session
):

    return repository.get_applications(db)


def retry_failed_application(db: Session, application_id: int):
    application = db.get(Application, application_id)
    if application is None:
        raise HTTPException(status_code=404, detail="Application not found")
    if application.status != "FAILED":
        raise HTTPException(status_code=400, detail="Only a failed application can be retried")

    application.status = "PENDING"
    application.processing_attempts = 0
    application.processing_started_at = None
    db.commit()
    return {
        "application_id": application.id,
        "status": application.status,
    }