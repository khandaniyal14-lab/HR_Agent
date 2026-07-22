from sqlalchemy.orm import Session

from .models import Application
from . import repository



def create_application(
    db,
    data
):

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