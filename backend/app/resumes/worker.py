from apscheduler.schedulers.background import BackgroundScheduler
from sqlalchemy.orm import Session

from app.core.database import SessionLocal

from app.applications.models import Application
from app.candidates.models import Candidate

from app.resumes.extractor import extract_resume_text
from app.resumes.parser import extract_candidate_details
import json

scheduler = BackgroundScheduler()



def process_pending_resumes():

    db: Session = SessionLocal()
    
    print(f"Starting resume processing job...")
    try:
        applications = (
            db.query(Application)
            .filter(
                Application.status == "PENDING"
            )
            .all()
        )


        for application in applications:

            if not application.attachment_path:
                print(f"Application {application.id} has no attachment. Skipping.")
                continue


            existing = (
                db.query(Candidate)
                .filter(
                    Candidate.application_id == application.id
                )
                .first()
            )


            if existing:
                print( f"Candidate for application {application.id} already exists. Skipping.")
                continue


            application.status = "PROCESSING"


            db.commit()


            text = extract_resume_text(
                application.attachment_path
            )


            details = extract_candidate_details(
                text
            )


            candidate = Candidate(

                application_id=application.id,

                name=details.get("name"),

                email=details.get("email"),

                phone=details.get("phone"),

                skills=", ".join(
                    details.get("skills", [])
                ),

                projects=json.dumps(details.get("projects", [])),

                experience=json.dumps(details.get("experience",[])),

                resume_text=text

            )


            db.add(candidate)


            application.status = "PROCESSED"


            db.commit()
            db.refresh(candidate)

            from app.communication.service import send_application_received_email
            send_application_received_email(db,candidate)
            print(
                f"Candidate created: {candidate.name}"
            )


    except Exception as e:

        db.rollback()

        print(
            f"Resume processing failed: {e}"
        )


    finally:

        db.close()



def start_resume_worker():

    scheduler.add_job(
        process_pending_resumes,
        "interval",
        minutes=1,
        id="resume_processor",
        replace_existing=True
    )


    scheduler.start()