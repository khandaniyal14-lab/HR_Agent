import logging
from datetime import datetime, timezone

from sqlalchemy import or_
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.candidates.models import Candidate
from app.applications.models import Application
from app.jobs.models import Job
from app.communication.models import CandidateCommunication, EmailTemplate

from app.communication.templates import (
    TEMPLATE_DEFAULTS,
    application_received_template,
    interview_invitation_template,
    rejection_template,
    render_template,
)

from app.communication.gmail_sender import send_email

logger = logging.getLogger(__name__)


def _utcnow():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def list_email_templates(db: Session):
    stored = {
        row.kind: row
        for row in db.query(EmailTemplate).all()
    }
    templates = []
    for kind, default in TEMPLATE_DEFAULTS.items():
        row = stored.get(kind)
        templates.append({
            "kind": kind,
            "subject": row.subject if row else default["subject"],
            "body": row.body if row else default["body"],
            "placeholders": default["placeholders"],
        })
    return templates


def save_email_template(db: Session, kind: str, subject: str, body: str):
    normalized = kind.strip().upper()
    if normalized not in TEMPLATE_DEFAULTS:
        raise ValueError("Unknown email template")
    subject = subject.strip()
    body = body.strip()
    row = (
        db.query(EmailTemplate)
        .filter(EmailTemplate.kind == normalized)
        .first()
    )
    if row is None:
        row = EmailTemplate(kind=normalized, subject=subject, body=body)
        db.add(row)
    else:
        row.subject = subject
        row.body = body
    db.commit()
    db.refresh(row)
    return {
        "kind": row.kind,
        "subject": row.subject,
        "body": row.body,
        "placeholders": TEMPLATE_DEFAULTS[normalized]["placeholders"],
    }


def _rendered_template(db: Session, kind: str, values: dict, fallback):
    row = (
        db.query(EmailTemplate)
        .filter(EmailTemplate.kind == kind)
        .first()
    )
    if row is None:
        return fallback()
    return render_template(row.subject, row.body, values)


def send_application_received_email(
    db: Session,
    candidate: Candidate
):

    job_title = candidate.application.job.title
    subject, body = _rendered_template(
        db,
        "REGISTRATION",
        {
            "candidate_name": candidate.name,
            "job_title": job_title,
        },
        lambda: application_received_template(candidate.name, job_title),
    )


    query = (
        db.query(CandidateCommunication)
        .filter(
            CandidateCommunication.candidate_id == candidate.id,
            CandidateCommunication.type == "APPLICATION_RECEIVED",
            or_(
                CandidateCommunication.status.is_(None),
                CandidateCommunication.status != "DUPLICATE",
            ),
        )
    )
    communication = query.with_for_update().first()

    if communication is None:
        communication = CandidateCommunication(
            candidate_id=candidate.id,
            type="APPLICATION_RECEIVED",
            subject=subject,
            body=body,
            status="PENDING",
            sent_at=None,
        )
        db.add(communication)
        try:
            db.commit()
        except IntegrityError:
            db.rollback()

        communication = query.with_for_update().first()
        if communication is None:
            raise RuntimeError(
                f"Could not create acknowledgment outbox entry for candidate {candidate.id}"
            )

    if communication.status == "SENT":
        logger.info(
            "Acknowledgment already recorded as sent",
            extra={"candidate_id": candidate.id},
        )
        return False

    communication.subject = subject
    communication.body = body
    communication.status = "SENDING"

    try:
        send_email(
            db,
            candidate.email,
            subject,
            body,
            rfc_message_id=(
                f"<application-received-{candidate.application_id}@smart-hr.local>"
            ),
        )
        communication.status = "SENT"
        communication.sent_at = _utcnow()
        db.commit()
    except Exception:
        db.rollback()
        logger.exception(
            "Application acknowledgment remains queued for retry",
            extra={
                "candidate_id": candidate.id,
                "application_id": candidate.application_id,
            },
        )
        raise

    logger.info(
        "Application acknowledgment sent",
        extra={
            "candidate_id": candidate.id,
            "application_id": candidate.application_id,
        },
    )
    return True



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


    subject, body = _rendered_template(
        db,
        "SCHEDULE",
        {
            "candidate_name": candidate.name,
            "job_title": job.title,
            "interview_date": interview_date,
            "interview_time": interview_time,
        },
        lambda: interview_invitation_template(
            candidate.name,
            job.title,
            interview_date,
            interview_time,
        ),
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

        sent_at=_utcnow()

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

    db.query(Candidate).filter(Candidate.id == candidate.id).with_for_update().one()
    already_sent = (
        db.query(CandidateCommunication)
        .filter(
            CandidateCommunication.candidate_id == candidate.id,
            CandidateCommunication.type == "REJECTION",
            CandidateCommunication.status == "SENT",
        )
        .first()
    )
    if already_sent is not None:
        return False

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

        sent_at=_utcnow()

    )


    db.add(communication)

    db.commit()
    return True


