import os

from app.jobs.models import Job
from app.applications.models import Application
from app.candidates.models import Candidate
from app.matching.models import CandidateScore
from app.communication.models import CandidateCommunication



def delete_job_data(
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
            Application.job_id == job_id
        )
        .all()
    )



    for application in applications:


        candidate = (
            db.query(Candidate)
            .filter(
                Candidate.application_id == application.id
            )
            .first()
        )



        # Delete raw resume file

        if application.attachment_path:

            if os.path.exists(
                application.attachment_path
            ):

                os.remove(
                    application.attachment_path
                )



        if candidate:


            scores = (
                db.query(CandidateScore)
                .filter(
                    CandidateScore.candidate_id == candidate.id
                )
                .all()
            )


            for score in scores:

                db.delete(score)



            communications = (
                db.query(CandidateCommunication)
                .filter(
                    CandidateCommunication.candidate_id == candidate.id
                )
                .all()
            )


            for communication in communications:

                db.delete(communication)



            db.delete(candidate)



        db.delete(application)



    db.delete(job)


    db.commit()



    return {
        "message": "Job data deleted successfully"
    }