from datetime import datetime

from sqlalchemy.orm import Session

from app.candidates.models import Candidate
from app.applications.models import Application
from app.jobs.models import Job
from app.communication.models import CandidateCommunication

from app.communication.templates import (
    application_received_template,
    interview_invitation_template,
    rejection_template
)

from app.communication.gmail_sender import send_email



def send_application_received_email(
    db: Session,
    candidate: Candidate
):

    subject, body = application_received_template(

        candidate.name,

        candidate.application.job.title

    )


    send_email(

        db,

        candidate.email,

        subject,

        body

    )


    communication = CandidateCommunication(

        candidate_id=candidate.id,

        type="APPLICATION_RECEIVED",

        subject=subject,

        body=body,

        status="SENT",

        sent_at=datetime.utcnow()

    )


    db.add(communication)
    print("initial application sent")
    db.commit()



def send_interview_email(
    db: Session,
    candidate_id: int,
    interview_date: str,
    interview_time: str
):

    candidate = (
        db.query(Candidate)
        .filter(
            Candidate.id == candidate_id
        )
        .first()
    )

    if not candidate:
        raise Exception("Candidate not found")


    application = (
        db.query(Application)
        .filter(
            Application.id == candidate.application_id
        )
        .first()
    )

    if not application:
        raise Exception("Application not found")


    job = (
        db.query(Job)
        .filter(
            Job.id == application.job_id
        )
        .first()
    )

    if not job:
        raise Exception("Job not found")


    subject, body = interview_invitation_template(

        candidate.name,

        job.title,

        interview_date,

        interview_time

    )


    send_email(

        db,

        candidate.email,

        subject,

        body

    )


    communication = CandidateCommunication(

        candidate_id=candidate.id,

        type="INTERVIEW_INVITATION",

        subject=subject,

        body=body,

        status="SENT",

        sent_at=datetime.utcnow()

    )


    db.add(communication)

    db.commit()

    return {
        "message": "Interview invitation sent successfully"
    }



def send_rejection_email(
    db: Session,
    candidate: Candidate
):

    subject, body = rejection_template(

        candidate.name,

        candidate.application.job.title

    )


    send_email(

        db,

        candidate.email,

        subject,

        body

    )


    communication = CandidateCommunication(

        candidate_id=candidate.id,

        type="REJECTION",

        subject=subject,

        body=body,

        status="SENT",

        sent_at=datetime.utcnow()

    )


    db.add(communication)

    db.commit()


