import logging

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.applications.models import Application
from app.email.gmail_service import (
    extract_attachments,
    extract_body,
    extract_email_headers,
    get_email_details,
    get_unread_emails,
    mark_as_read,
    mark_as_unread,
)
from app.core.pipeline_log import pipeline_log
from app.email.matcher import match_job
from app.shared.file_storage import save_resume_file

logger = logging.getLogger(__name__)


def _mark_message_read(service, message_id):
    try:
        mark_as_read(service, message_id)
    except Exception:
        logger.exception(
            "Could not mark ingested Gmail message as read",
            extra={"gmail_message_id": message_id},
        )


def _keep_message_unread(service, message_id):
    try:
        mark_as_unread(service, message_id)
    except Exception:
        logger.exception(
            "Could not keep Gmail message unread",
            extra={"gmail_message_id": message_id},
        )


def _get_or_create_application(
    db: Session,
    message_id: str,
    job_id: int,
    sender: str,
    subject: str,
    body: str,
):
    query = db.query(Application).filter(Application.message_id == message_id)
    application = query.with_for_update().first()
    if application:
        return application, False

    application = Application(
        job_id=job_id,
        sender_email=sender,
        subject=subject,
        body=body,
        message_id=message_id,
    )
    db.add(application)

    try:
        db.commit()
        db.refresh(application)
        return application, True
    except IntegrityError:
        db.rollback()
        application = query.with_for_update().first()
        if application is None:
            raise
        return application, False


def process_unread_emails(
    service,
    db: Session,
    max_messages: int | None = None,
):
    messages = get_unread_emails(service, max_results=max_messages)
    logger.info(
        "Fetched unread Gmail batch",
        extra={
            "batch_size": len(messages),
            "gmail_message_ids": [message["id"] for message in messages],
        },
    )

    application_ids = []
    saved = 0
    left_unread = 0
    for message in messages:
        message_id = message["id"]
        application_id = None
        try:
            email = get_email_details(service, message_id)
            existing = (
                db.query(Application)
                .filter(Application.message_id == message_id)
                .first()
            )

            if existing and existing.attachment_path:
                application_ids.append(existing.id)
                _mark_message_read(service, message_id)
                continue

            headers = extract_email_headers(email)
            job = None
            if existing is None:
                job = match_job(db, headers["subject"])
                if not job:
                    logger.info(
                        "No open job matches this subject; leaving the email unread",
                        extra={
                            "gmail_message_id": message_id,
                        },
                    )
                    _keep_message_unread(service, message_id)
                    left_unread += 1
                    continue

            files = extract_attachments(service, email)
            if not files:
                logger.info(
                    "Email has no supported resume attachment",
                    extra={
                        "gmail_message_id": message_id,
                    },
                )
                if existing is None:
                    _mark_message_read(service, message_id)
                continue

            if existing is None:
                application, _ = _get_or_create_application(
                    db,
                    message_id,
                    job.id,
                    headers["sender"],
                    headers["subject"],
                    extract_body(email["payload"]),
                )
            else:
                application = existing

            application_id = application.id
            if not application.attachment_path:
                file = files[0]
                saved_path = save_resume_file(
                    application.id,
                    file["filename"],
                    file["data"],
                )
                application.attachment_path = saved_path
                db.commit()

            application_ids.append(application.id)
            saved += 1
            _mark_message_read(service, message_id)
            logger.info(
                "Application email ingested",
                extra={
                    "application_id": application.id,
                    "gmail_message_id": message_id,
                },
            )
        except Exception:
            db.rollback()
            logger.exception(
                "Application email ingestion failed",
                extra={
                    "application_id": application_id,
                    "gmail_message_id": message_id,
                },
            )

    pipeline_log(
        f"Saved {saved} applicant." if saved == 1 else f"Saved {saved} applicants."
    )
    if left_unread:
        pipeline_log(
            "Left 1 email unread. No open job matched the subject."
            if left_unread == 1
            else f"Left {left_unread} emails unread. No open job matched the subject."
        )
    logger.info(
        "Finished Gmail ingestion batch",
        extra={
            "batch_size": len(messages),
            "application_ids": application_ids,
        },
    )
    return application_ids
