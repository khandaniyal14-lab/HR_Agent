from pydantic import BaseModel
from datetime import datetime

class CloseJobRequest(BaseModel):

    job_id: int

class JobCreate(BaseModel):

    title: str
    description: str
    requirements: str



class JobUpdate(BaseModel):

    title: str | None = None
    description: str | None = None
    requirements: str | None = None
    status: str | None = None



class JobResponse(BaseModel):

    id: int
    title: str
    description: str
    requirements: str
    status: str
    created_at: datetime
    updated_at: datetime


    class Config:
        from_attributes = True