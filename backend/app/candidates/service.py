from sqlalchemy.orm import Session

from . import repository
from .models import Candidate


def create_candidate(
    db: Session,
    data
):

    candidate = Candidate(

        application_id=data.application_id,

        name=data.name,

        email=data.email,

        phone=data.phone,

        resume_text=data.resume_text

    )

    return repository.create_candidate(
        db,
        candidate
    )


def get_candidates(
    db: Session
):

    return repository.get_candidates(db)


def get_candidate(
    db: Session,
    candidate_id: int
):

    return repository.get_candidate(
        db,
        candidate_id
    )



def hire_candidate(
    db,
    candidate_id: int
):

    candidate = (
        db.query(Candidate)
        .filter(
            Candidate.id == candidate_id
        )
        .first()
    )

    if not candidate:
        raise Exception(
            "Candidate not found"
        )


    candidate.status = "HIRED"


    db.commit()


    return {
        "message": "Candidate hired successfully"
    }