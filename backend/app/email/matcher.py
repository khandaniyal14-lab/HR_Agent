from sqlalchemy.orm import Session

from app.jobs.models import Job


def match_job(
    db: Session,
    subject: str
):

    jobs = (
        db.query(Job)
        .filter(Job.status == "OPEN")
        .all()
    )


    for job in jobs:

        if job.title.lower() in subject.lower():

            return job


    return None