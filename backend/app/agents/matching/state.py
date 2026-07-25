from typing import TypedDict

from sqlalchemy.orm import Session



class MatchingAgentState(TypedDict):

    db: Session

    candidate_id: int

    job_id: int

    score: int

    reason: str

    strengths: str

    weaknesses: str