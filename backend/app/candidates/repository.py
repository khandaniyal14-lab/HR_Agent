from sqlalchemy.orm import Session

from .models import Candidate


def create_candidate(
    db: Session,
    candidate: Candidate
):

    db.add(candidate)

    db.commit()

    db.refresh(candidate)

    return candidate


def get_candidates(
    db: Session
):

    return db.query(Candidate).all()


def get_candidate(
    db: Session,
    candidate_id: int
):

    return (
        db.query(Candidate)
        .filter(Candidate.id == candidate_id)
        .first()
    )