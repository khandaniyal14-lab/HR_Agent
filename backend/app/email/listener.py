from app.email.gmail_service import (
    get_unread_emails,
    get_email_details,
    extract_email_headers,
    extract_body,
    extract_attachments,
    mark_as_read
)
from app.agents.resume.service import run_resume_agent
from app.email.matcher import match_job
from app.applications.models import Application
from app.applications.repository import application_exists
from app.agents.communication.service import run_communication_agent
from app.shared.file_storage import save_resume_file
import traceback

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



            db.refresh(application)

            candidate_result = run_resume_agent(
                db,

                application.id

            )

            candidate_id = candidate_result.get("candidate_id")

            run_communication_agent(
                db,
                candidate_id,
                "application_received"

            )

            mark_as_read(
                service,        
                message["id"]
            )
            



            print(
                f"Application saved: {headers['subject']} from {headers['sender']}"
            )


        except Exception:
            traceback.print_exc()
            db.rollback()