from typing import TypedDict

from sqlalchemy.orm import Session

from app.candidates.models import Candidate
from app.jobs.models import Job


class MatchingAgentState(TypedDict):

    db: Session

    candidate_id: int

    job_id: int

    candidate: Candidate

    job: Job

    score: int

    reason: str

    strengths: str

    weaknesses: str