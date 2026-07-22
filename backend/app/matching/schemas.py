from datetime import datetime

from pydantic import BaseModel



class CandidateScoreResponse(BaseModel):

    id: int

    candidate_id: int

    job_id: int

    score: float

    reason: str | None

    strengths: str | None

    weaknesses: str | None

    created_at: datetime


    class Config:
        from_attributes = True