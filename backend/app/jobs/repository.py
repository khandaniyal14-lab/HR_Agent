from sqlalchemy.orm import Session

from .models import Job


def create_job(
    db: Session,
    job: Job
):

    db.add(job)
    db.commit()
    db.refresh(job)

    return job



def get_jobs(
    db: Session
):

    return db.query(Job).all()



def get_job_by_id(
    db: Session,
    job_id: int
):

    return (
        db.query(Job)
        .filter(Job.id == job_id)
        .first()
    )



def update_job(
    db: Session,
    job,
    data
):

    for key,value in data.items():

        setattr(
            job,
            key,
            value
        )


    db.commit()
    db.refresh(job)

    return job



def delete_job(
    db: Session,
    job
):

    db.delete(job)
    db.commit()