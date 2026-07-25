from app.candidates.models import Candidate
from app.jobs.models import Job

from app.matching.service import evaluate_candidate_match



def evaluate_match_node(
    state
):

    db = state["db"]


    candidate = (
        db.query(Candidate)
        .filter(
            Candidate.id == state["candidate_id"]
        )
        .first()
    )


    job = (
        db.query(Job)
        .filter(
            Job.id == state["job_id"]
        )
        .first()
    )


    result = evaluate_candidate_match(

        db,

        candidate,

        job

    )


    if result:

        state["score"] = result.score

        state["reason"] = result.reason

        state["strengths"] = result.strengths

        state["weaknesses"] = result.weaknesses


    return state