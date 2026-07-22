from email.mime.text import MIMEText

from googleapiclient.discovery import build

from app.email.service import load_gmail_service



def send_email(
    db,
    to_email,
    subject,
    body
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


    encoded_message = (
        __import__("base64")
        .urlsafe_b64encode(
            message.as_bytes()
        )
        .decode()
    )


    gmail_service.users().messages().send(

        userId="me",

        body={
            "raw": encoded_message
        }

    ).execute()



    return True