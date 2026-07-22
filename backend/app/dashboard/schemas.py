from pydantic import BaseModel


class DashboardResponse(BaseModel):

    total_jobs: int

    open_jobs: int

    total_applications: int

    pending_applications: int

    processed_applications: int

    total_candidates: int

    total_scores: int

from typing import List


class DashboardCandidate(BaseModel):

    candidate_id: int

    name: str | None

    email: str | None

    score: float

    reason: str | None

    strengths: str | None

    weaknesses: str | None



class DashboardJob(BaseModel):

    id: int

    title: str

    status: str

    candidates: List[DashboardCandidate]