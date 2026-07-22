from sqlalchemy.orm import Session

from app.jobs.models import Job
from app.candidates.models import Candidate
from app.matching.similarity import cosine_similarity
from app.matching.models import CandidateScore
from app.matching.embeddings import create_embedding
from app.matching.evaluator import evaluate_candidate


def create_candidate_embedding(
    db: Session,
    candidate: Candidate
):

    embedding = create_embedding(
        candidate.resume_text
    )

    candidate.embedding = embedding

    db.commit()

    return candidate



def create_job_embedding(
    db: Session,
    job: Job
):

    text = f"""
    {job.title}

    {job.description}

    {job.requirements}
    """

    embedding = create_embedding(
        text
    )

    job.embedding = embedding

    db.commit()

    return job


def evaluate_candidate_match(
    db: Session,
    candidate: Candidate,
    job: Job
):

    job_text = f"""
    {job.title}

    {job.description}

    {job.requirements}
    """


    result = evaluate_candidate(
        candidate.resume_text,
        job_text
    )


    candidate_score = CandidateScore(

        candidate_id=candidate.id,

        job_id=job.id,

        score=result["score"],

        reason=result["reason"],

        strengths=", ".join(
            result["strengths"]
        ),

        weaknesses=", ".join(
            result["weaknesses"]
        )
    )


    db.add(candidate_score)

    db.commit()

    db.refresh(candidate_score)


    return candidate_score


from .repository import get_job_rankings



def get_candidate_rankings(
    db: Session,
    job_id: int
):

    return get_job_rankings(
        db,
        job_id
    )