from pydantic import BaseModel
from datetime import datetime


class ApplicationCreate(BaseModel):

    job_id:int

    sender_email:str

    subject:str

    body:str | None = None

    attachment_path:str | None = None

    message_id:str 


class ApplicationResponse(BaseModel):

    id:int

    job_id:int

    sender_email:str

    subject:str

    body:str | None

    attachment_path:str | None

    status:str

    created_at:datetime


    class Config:
        from_attributes=True