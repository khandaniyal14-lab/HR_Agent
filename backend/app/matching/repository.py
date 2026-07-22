from sqlalchemy.orm import Session

from .models import CandidateScore



def get_job_rankings(
    db: Session,
    job_id: int
):

    return (
        db.query(CandidateScore)
        .filter(
            CandidateScore.job_id == job_id
        )
        .order_by(
            CandidateScore.score.desc()
        )
        .all()
    )