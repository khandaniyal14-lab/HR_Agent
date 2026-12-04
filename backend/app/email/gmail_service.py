import base64
import logging
import random
import time

import httplib2
from google.auth.exceptions import TransportError
from google_auth_httplib2 import AuthorizedHttp
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

from app.shared.file_storage import MAX_RESUME_BYTES

logger = logging.getLogger(__name__)
GMAIL_HTTP_TIMEOUT_SECONDS = 15
GMAIL_MAX_ATTEMPTS = 3


def is_transient_gmail_error(error):
    status = getattr(getattr(error, "resp", None), "status", None)
    if status in (408, 429) or (status is not None and status >= 500):
        return True

    return isinstance(
        error,
        (
            ConnectionError,
            TimeoutError,
            TransportError,
            httplib2.HttpLib2Error,
        ),
    )


def execute_gmail_request(
    request,
    operation,
    *,
    context=None,
    max_attempts=GMAIL_MAX_ATTEMPTS,
):
    for attempt in range(1, max_attempts + 1):
        started_at = time.perf_counter()
        try:
            result = request.execute(num_retries=0)
        except Exception as error:
            duration = round(time.perf_counter() - started_at, 3)
            if attempt < max_attempts and is_transient_gmail_error(error):
                logger.warning(
                    "Transient Gmail request failure; retrying",
                    extra={
                        "operation": operation,
                        "context": context,
                        "attempt": attempt,
                        "max_attempts": max_attempts,
                        "duration_seconds": duration,
                        "error": str(error),
                    },
                )
                time.sleep(
                    min(0.5 * (2 ** (attempt - 1)) + random.random() * 0.25, 4)
                )
                continue

            logger.exception(
                "Gmail request failed",
                extra={
                    "operation": operation,
                    "context": context,
                    "attempt": attempt,
                    "max_attempts": max_attempts,
                    "duration_seconds": duration,
                },
            )
            raise

        logger.info(
            "Gmail request completed",
            extra={
                "operation": operation,
                "context": context,
                "attempt": attempt,
                "duration_seconds": round(time.perf_counter() - started_at, 3),
            },
        )
        return result

    raise RuntimeError(f"Gmail request exhausted retries: {operation}")

def extract_email_headers(message):

    headers = (
        message["payload"]
        .get("headers", [])
    )

    data = {}

    for header in headers:

        name = header["name"]

        value = header["value"]

        if name == "From":
            data["sender"] = value

        if name == "Subject":
            data["subject"] = value


    return data




def get_gmail_service(
    access_token: str,
    refresh_token: str,
    token_expiry,
    client_id: str,
    client_secret: str
):

    credentials = Credentials(

        token=access_token,

        refresh_token=refresh_token,

        token_uri="https://oauth2.googleapis.com/token",

        client_id=client_id,

        client_secret=client_secret,

        expiry=token_expiry

    )


    http = AuthorizedHttp(
        credentials,
        http=httplib2.Http(timeout=GMAIL_HTTP_TIMEOUT_SECONDS),
    )

    service = build(
        "gmail",
        "v1",
        http=http,
        cache_discovery=False,
    )


    return service



UNREAD_PAGE_SIZE = 100
UNREAD_FETCH_LIMIT = 500


def get_unread_emails(service, max_results=None):

    limit = UNREAD_FETCH_LIMIT if max_results is None else max_results
    messages = []
    page_token = None

    while len(messages) < limit:
        list_args = {
            "userId": "me",
            "q": "is:unread",
            "maxResults": min(UNREAD_PAGE_SIZE, limit - len(messages)),
        }
        if page_token:
            list_args["pageToken"] = page_token
        request = (
            service.users()
            .messages()
            .list(**list_args)
        )
        response = execute_gmail_request(
            request,
            "list_unread_messages",
        )
        messages.extend(response.get("messages", []))
        page_token = response.get("nextPageToken")
        if not page_token:
            break

    if not messages:
        logger.info("No unread Gmail messages found")

    return messages


def get_email_details(
    service,
    message_id
):

    request = (
        service.users()
        .messages()
        .get(
            userId="me",
            id=message_id,
            format="full"
        )
    )

    return execute_gmail_request(
        request,
        "get_message",
        context=message_id,
    )



def extract_body(payload):

    body = ""


    if "parts" in payload:

        for part in payload["parts"]:

            if part["mimeType"] == "text/plain":

                data = part["body"].get("data")

                if data:
                    body += base64.urlsafe_b64decode(
                        data
                    ).decode(
                        "utf-8"
                    )


            elif "parts" in part:

                body += extract_body(part)


    else:

        data = payload["body"].get("data")

        if data:

            body = base64.urlsafe_b64decode(
                data
            ).decode(
                "utf-8"
            )


    return body



def extract_attachments(
    service,
    message
):

    attachments = []


    def process_parts(parts):

        for part in parts:

            filename = part.get(
                "filename"
            )


            body = part.get(
                "body",
                {}
            )


            if filename and body.get("attachmentId"):

                size = body.get("size") or 0
                if size > MAX_RESUME_BYTES:
                    logger.info(
                        "Skipped resume attachment over 10 MB",
                        extra={"gmail_message_id": message.get("id"), "bytes": size},
                    )
                    continue

                request = (
                    service.users()
                    .messages()
                    .attachments()
                    .get(
                        userId="me",
                        messageId=message["id"],
                        id=body["attachmentId"]
                    )
                )

                attachment = execute_gmail_request(
                    request,
                    "get_attachment",
                    context=message["id"],
                )


                file_data = base64.urlsafe_b64decode(
                    attachment["data"]
                )
                if len(file_data) > MAX_RESUME_BYTES:
                    logger.info(
                        "Skipped resume attachment over 10 MB",
                        extra={
                            "gmail_message_id": message.get("id"),
                            "bytes": len(file_data),
                        },
                    )
                    continue

                attachments.append(
                    {
                        "filename": filename,

                        "data": file_data
                    }
                )

                return


            if "parts" in part:

                process_parts(
                    part["parts"]
                )
                if attachments:
                    return



    process_parts(
        message["payload"].get(
            "parts",
            []
        )
    )


    return attachments

def mark_as_read(
    service,
    message_id
):

    request = service.users().messages().modify(
        userId="me",
        id=message_id,
        body={
            "removeLabelIds": [
                "UNREAD"
            ]
        }
    )
    return execute_gmail_request(
        request,
        "mark_as_read",
        context=message_id,
    )


def mark_as_unread(
    service,
    message_id
):

    request = service.users().messages().modify(
        userId="me",
        id=message_id,
        body={
            "addLabelIds": [
                "UNREAD"
            ]
        }
    )
    return execute_gmail_request(
        request,
        "mark_as_unread",
        context=message_id,
    )


def find_sent_message(service, rfc_message_id):
    query_id = rfc_message_id.strip("<>")
    request = (
        service.users()
        .messages()
        .list(
            userId="me",
            q=f"in:sent rfc822msgid:{query_id}",
            maxResults=1,
        )
    )
    response = execute_gmail_request(
        request,
        "search_sent_message",
        context=query_id,
    )
    messages = response.get("messages", [])
    return messages[0] if messages else None