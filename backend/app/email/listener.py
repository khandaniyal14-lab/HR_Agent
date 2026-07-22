from app.email.gmail_service import (
    get_unread_emails,
    get_email_details,
    extract_email_headers,
    extract_body,
    extract_attachments,
    mark_as_read
)

from app.email.matcher import match_job
from app.applications.models import Application
from app.applications.repository import application_exists

from app.shared.file_storage import save_resume_file


def process_unread_emails(
    service,
    db
):

    messages = get_unread_emails(service)


    for message in messages:

        try:

            email = get_email_details(
                service,
                message["id"]
            )


            existing = (
                db.query(Application)
                .filter(
                    Application.message_id == message["id"]
                )
                .first()
            )


            if existing:

                mark_as_read(
                    service,
                    message["id"]
                )

                continue



            headers = extract_email_headers(
                email
            )


            job = match_job(
                db,
                headers["subject"]
            )


            if not job:

                print(
                    f"No matching job: {headers['subject']}"
                )

                mark_as_read(
                    service,
                    message["id"]
                )

                continue



            body = extract_body(
                email["payload"]
            )



            files = extract_attachments(
                service,
                email
            )



            if not files:

                print(
                    f"No attachment found: {headers['subject']} from {headers['sender']}"
                )

                mark_as_read(
                    service,
                    message["id"]
                )

                continue



            # Create application first to get ID

            application = Application(

                job_id=job.id,

                sender_email=headers["sender"],

                subject=headers["subject"],

                body=body,

                message_id=message["id"]

            )


            db.add(application)

            db.commit()

            db.refresh(application)



            # Save attachment using application ID

            file = files[0]


            saved_path = save_resume_file(

                application.id,

                file["filename"],

                file["data"]

            )


            application.attachment_path = saved_path


            db.commit()



            mark_as_read(
                service,
                message["id"]
            )



            print(
                f"Application saved: {headers['subject']} from {headers['sender']}"
            )


        except Exception as e:

            db.rollback()

            print(
                f"Failed to process email {message.get('id')}: {e}"
            )