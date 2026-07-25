from apscheduler.schedulers.background import BackgroundScheduler

from app.core.database import SessionLocal

from app.candidates.models import Candidate
from app.applications.models import Application
from app.jobs.models import Job
from app.matching.models import CandidateScore
from app.agents.matching.service import run_matching_agent

from app.matching.service import evaluate_candidate_match


scheduler = BackgroundScheduler()



def process_candidates():

    db = SessionLocal()

    try:

        candidates = (
            db.query(Candidate)
            .all()
        )


        for candidate in candidates:


            application = (
                db.query(Application)
                .filter(
                    Application.id == candidate.application_id
                )
                .first()
            )


            if not application:
                continue


            job = (
                db.query(Job)
                .filter(
                    Job.id == application.job_id
                )
                .first()
            )


            if not job:
                continue


            existing = (
                db.query(CandidateScore)
                .filter(
                    CandidateScore.candidate_id == candidate.id,
                    CandidateScore.job_id == job.id
                )
                .first()
            )


            if existing:
                continue


            run_matching_agent(
                db, candidate.id, job.id
            )


            print(
                f"Scored candidate {candidate.id} for job {job.id}"
            )


    except Exception as e:

        db.rollback()

        print(
            f"Matching failed: {e}"
        )


    finally:

        db.close()







def start_matching_worker():


    scheduler.add_job(

        process_candidates,

        "interval",

        minutes=1,

        id="candidate_matching",

        replace_existing=True

    )


    scheduler.start()