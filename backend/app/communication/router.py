from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.core.database import get_db

from .schemas import EmailTemplateResponse, EmailTemplateUpdate, InterviewInvitationRequest
from .service import list_email_templates, save_email_template


router = APIRouter(
    prefix="/communication",
    tags=["Communication"],
    dependencies=[Depends(get_current_user)],
)

from app.agents.communication.service import run_communication_agent


@router.get("/templates", response_model=list[EmailTemplateResponse])
def read_email_templates(db: Session = Depends(get_db)):
    return list_email_templates(db)


@router.put("/templates/{kind}", response_model=EmailTemplateResponse)
def update_email_template(
    kind: str,
    data: EmailTemplateUpdate,
    db: Session = Depends(get_db),
):
    try:
        return save_email_template(db, kind, data.subject, data.body)
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error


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

