from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db

from .schemas import InterviewInvitationRequest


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

        db=db,

        candidate_id=request.candidate_id,

        email_type="interview",

        interview_date=request.interview_date,

        interview_time=request.interview_time

    )

