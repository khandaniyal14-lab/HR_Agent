from sqlalchemy.orm import Session

from app.jobs.models import Job
from app.applications.models import Application
from app.candidates.models import Candidate
from app.matching.models import CandidateScore
from sqlalchemy.orm import Session

def get_dashboard_data(
    db: Session
):

    return {

        "total_jobs": db.query(Job).count(),

        "open_jobs": (
            db.query(Job)
            .filter(Job.status == "OPEN")
            .count()
        ),

        "total_applications": (
            db.query(Application).count()
        ),

        "pending_applications": (
            db.query(Application)
            .filter(Application.status == "PENDING")
            .count()
        ),

        "processed_applications": (
            db.query(Application)
            .filter(Application.status == "PROCESSED")
            .count()
        ),

        "total_candidates": (
            db.query(Candidate).count()
        ),

        "total_scores": (
            db.query(CandidateScore).count()
        )

    }

def get_dashboard_jobs(
    db: Session
):

    jobs = db.query(Job).all()

    data = []

    for job in jobs:

        scores = (
            db.query(CandidateScore)
            .filter(
                CandidateScore.job_id == job.id
            )
            .order_by(
                CandidateScore.score.desc()
            )
            .all()
        )

        candidates = []

        for score in scores:

            candidate = (
                db.query(Candidate)
                .filter(
                    Candidate.id == score.candidate_id
                )
                .first()
            )

            candidates.append({

                "candidate_id": candidate.id,

                "name": candidate.name,

                "email": candidate.email,

                "score": score.score,

                "reason": score.reason,

                "strengths": score.strengths,

                "weaknesses": score.weaknesses

            })

        data.append({

            "id": job.id,

            "title": job.title,

            "status": job.status,

            "candidates": candidates

        })

    return data