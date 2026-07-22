from sqlalchemy.orm import Session

from .models import Application


def create_application(
    db: Session,
    application: Application
):

    existing = (
        db.query(Application)
        .filter(Application.message_id == application.message_id)
        .first()
    )

    if existing:
        return existing

    db.add(application)

    db.commit()

    db.refresh(application)

    return application



def get_applications(
    db:Session
):

    return (
        db.query(Application)
        .all()
    )


def application_exists(
    db: Session,
    message_id: str
):

    return (
        db.query(Application)
        .filter(
            Application.message_id == message_id
        )
        .first()
    )