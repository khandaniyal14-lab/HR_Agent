from sqlalchemy.orm import Session

from app.resumes.extractor import extract_resume_text
from app.candidates.models import Candidate
from app.applications.models import Application
from app.resumes.parser import extract_candidate_details


def process_application_resume(
    db: Session,
    application: Application
):

    text = extract_resume_text(
        application.attachment_path
    )


    details = extract_candidate_details(
        text
    )


    projects = "\n\n".join(
        [
            f"{project.get('name')}: {project.get('summary')}"
            for project in details.get("projects", [])
        ]
    )


    experience = "\n\n".join(
        [
            f"{exp.get('company')} ({exp.get('duration')}): {exp.get('summary')}"
            for exp in details.get("experience", [])
        ]
    )


    candidate = Candidate(

        application_id=application.id,

        name=details.get("name"),

        email=details.get("email"),

        phone=details.get("phone"),


        skills=", ".join(
            details.get("skills", [])
        ),


        projects=projects,


        experience=experience,


        resume_text=text

    )


    db.add(candidate)

    application.status = "PROCESSED"


    db.commit()

    db.refresh(candidate)

    from app.communication.service import send_application_received_email
    send_application_received_email(db,candidate)
    return candidate

def process_resume_by_application(
    db: Session,
    application_id: int
):

    application = (
        db.query(Application)
        .filter(
            Application.id == application_id
        )
        .first()
    )


    if not application:
        return None


    return process_application_resume(
        db,
        application
    )