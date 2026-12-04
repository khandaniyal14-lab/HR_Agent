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

    phone: str | None = None

    skills: str | None = None

    projects: str | None = None

    experience: str | None = None



class DashboardPipelineItem(BaseModel):

    application_id: int

    subject: str | None

    sender_email: str | None

    candidate_id: int | None = None

    name: str | None = None

    pipeline_status: str

    score: float | None = None


class DashboardJob(BaseModel):

    id: int

    title: str

    status: str

    candidate_total: int = 0

    pipeline_total: int = 0

    active_applications: int = 0

    candidates: List[DashboardCandidate]

    pipeline: List[DashboardPipelineItem] = []