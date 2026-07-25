from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db

from .schemas import InterviewInvitationRequest
from .service import send_interview_email
from .service import close_job_and_send_rejections


router = APIRouter(
    prefix="/communication",
    tags=["Communication"]
)

from app.agents.communication.service import run_communication_agent
@router.post("/interview")
def interview_invitation(

    request: InterviewInvitationRequest,

    db: Session = Depends(get_db)

):

    return run_communication_agent(

        db,

        request.candidate_id,

        request.interview_date,

        request.interview_time

    )   


@router.post("/close-job/{job_id}")
def close_job(

    job_id: int,

    db: Session = Depends(get_db)

):

    return close_job_and_send_rejections(

        db,

        job_id

    )