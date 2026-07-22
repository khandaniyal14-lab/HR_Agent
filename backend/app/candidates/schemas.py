from datetime import datetime

from pydantic import BaseModel


class CandidateCreate(BaseModel):

    application_id: int

    name: str | None = None

    email: str | None = None

    phone: str | None = None

    resume_text: str



class CandidateResponse(BaseModel):

    id: int

    application_id: int

    name: str | None

    email: str | None

    phone: str | None

    resume_text: str

    created_at: datetime


    class Config:
        from_attributes = True




class HireCandidateRequest(BaseModel):

    candidate_id: int