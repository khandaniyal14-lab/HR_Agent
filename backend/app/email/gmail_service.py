from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials
import base64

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


    service = build(
        "gmail",
        "v1",
        credentials=credentials
    )


    return service



def get_unread_emails(service):

    response = (
        service.users()
        .messages()
        .list(
            userId="me",
            q="is:unread newer_than:3m"
        )
        .execute()
    )
    if "messages" not in response:
        print("No new unread emails found.")

    return response.get("messages", [])


def get_email_details(
    service,
    message_id
):

    message = (
        service.users()
        .messages()
        .get(
            userId="me",
            id=message_id,
            format="full"
        )
        .execute()
    )

    return message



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


                attachment = (
                    service.users()
                    .messages()
                    .attachments()
                    .get(
                        userId="me",
                        messageId=message["id"],
                        id=body["attachmentId"]
                    )
                    .execute()
                )


                file_data = base64.urlsafe_b64decode(
                    attachment["data"]
                )


                attachments.append(
                    {
                        "filename": filename,

                        "data": file_data
                    }
                )



            if "parts" in part:

                process_parts(
                    part["parts"]
                )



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

    service.users().messages().modify(
        userId="me",
        id=message_id,
        body={
            "removeLabelIds": [
                "UNREAD"
            ]
        }
    ).execute()