import logging
import random
import time
from email.mime.text import MIMEText

from app.email.service import load_gmail_service
from app.email.gmail_service import (
    execute_gmail_request,
    find_sent_message,
    is_transient_gmail_error,
    GMAIL_MAX_ATTEMPTS,
)

logger = logging.getLogger(__name__)



def send_email(
    db,
    to_email,
    subject,
    body,
    rfc_message_id=None,
):

    gmail_service = load_gmail_service(
        db
    )


    if not gmail_service:

        raise Exception(
            "Gmail connection not found"
        )


    message = MIMEText(
        body
    )


    message["to"] = to_email

    message["subject"] = subject

    if rfc_message_id:
        message["Message-ID"] = rfc_message_id


    encoded_message = (
        __import__("base64")
        .urlsafe_b64encode(
            message.as_bytes()
        )
        .decode()
    )


    request = gmail_service.users().messages().send(
        userId="me",
        body={
            "raw": encoded_message
        }
    )

    if not rfc_message_id:
        return execute_gmail_request(
            request,
            "send_message",
            context=to_email,
        )

    for attempt in range(1, GMAIL_MAX_ATTEMPTS + 1):
        existing = find_sent_message(
            gmail_service,
            rfc_message_id,
        )
        if existing:
            logger.info(
                "Acknowledgment already exists in Gmail Sent",
                extra={
                    "rfc_message_id": rfc_message_id,
                    "gmail_message_id": existing.get("id"),
                },
            )
            return existing

        try:
            return execute_gmail_request(
                request,
                "send_acknowledgment",
                context=rfc_message_id,
                max_attempts=1,
            )
        except Exception as error:
            if (
                attempt >= GMAIL_MAX_ATTEMPTS
                or not is_transient_gmail_error(error)
            ):
                logger.exception(
                    "Acknowledgment send failed",
                    extra={
                        "rfc_message_id": rfc_message_id,
                        "attempt": attempt,
                        "max_attempts": GMAIL_MAX_ATTEMPTS,
                    },
                )
                raise

            logger.warning(
                "Acknowledgment send failed transiently; checking Sent before retry",
                extra={
                    "rfc_message_id": rfc_message_id,
                    "attempt": attempt,
                    "max_attempts": GMAIL_MAX_ATTEMPTS,
                    "error": str(error),
                },
            )
            time.sleep(min(0.5 * (2 ** (attempt - 1)) + random.random() * 0.25, 4))

    raise RuntimeError("Acknowledgment send exhausted retries")