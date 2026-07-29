from sqlalchemy.orm import Session

from .models import Job
from . import repository

from app.agents.audit.service import run_audit_agent
from app.agents.communication.service import run_communication_agent

def create_job(
    db: Session,
    data
):

    job = Job(
        title=data.title,
        description=data.description,
        requirements=data.requirements
    )


    return repository.create_job(
        db,
        job
    )



def get_jobs(
    db: Session
):

    return repository.get_jobs(db)



def get_job(
    db: Session,
    job_id:int
):

    return repository.get_job_by_id(
        db,
        job_id
    )



def update_job(
    db: Session,
    job_id:int,
    data
):

    job = repository.get_job_by_id(
        db,
        job_id
    )


    if not job:
        return None


    return repository.update_job(
        db,
        job,
        data.model_dump(
            exclude_none=True
        )
    )



def delete_job(
    db: Session,
    job_id:int
):

    job = repository.get_job_by_id(
        db,
        job_id
    )


    if not job:
        return False


    repository.delete_job(
        db,
        job
    )

    return True



from app.jobs.models import Job

from app.applications.models import Application

from app.candidates.models import Candidate

from app.communication.service import send_rejection_email



def close_job(
    db,
    job_id: int
):

    job = (
        db.query(Job)
        .filter(
            Job.id == job_id
        )
        .first()
    )


    if not job:

        raise Exception(
            "Job not found"
        )


    applications = (
        db.query(Application)
        .filter(
            Application.job_id == job.id
        )
        .all()
    )


    rejected_count = 0


    for application in applications:


        candidate = (
            db.query(Candidate)
            .filter(
                Candidate.application_id == application.id
            )
            .first()
        )


        if not candidate:

            continue


        if candidate.status == "HIRED":

            continue


        run_communication_agent(

            db = db,

            candidate_id = candidate.id,
            
            email_type= "rejection"

        )
        

        candidate.status = "REJECTED"


        rejected_count += 1



    job.status = "CLOSED"
    

    

    db.commit()

    run_audit_agent(
    
        db,
        job.id,
        None
    )

    return {

        "message": "Job closed successfully",

        "rejected_candidates": rejected_count

    }