from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.candidates.schemas import HireCandidateRequest
from app.candidates.service import hire_candidate
from app.core.database import get_db
from fastapi.responses import FileResponse

from app.applications.models import Application
from . import service
from .schemas import CandidateCreate, CandidateResponse
from app.candidates.models import Candidate
from pathlib import Path

router = APIRouter(
    prefix="/candidates",
    tags=["Candidates"]
)

@router.get("/{candidate_id}/resume")
def get_candidate_resume(

    candidate_id: int,

    db: Session = Depends(get_db)

):

    candidate = (
        db.query(Candidate)
        .filter(
            Candidate.id == candidate_id
        )
        .first()
    )


    if not candidate:

        raise HTTPException(
            404,
            "Candidate not found"
        )


    application = (
        db.query(Application)
        .filter(
            Application.id == candidate.application_id
        )
        .first()
    )


    if not application or not application.attachment_path:

        raise HTTPException(
            404,
            "Resume not found"
        )

    resume_type = Path(application.attachment_path).suffix.lower()
    return FileResponse(
        application.attachment_path,
        headers={
            "X-Resume-Type": resume_type
        }
    )




@router.post(
    "",
    response_model=CandidateResponse
)
def create_candidate(
    data: CandidateCreate,
    db: Session = Depends(get_db)
):

    return service.create_candidate(
        db,
        data
    )


@router.get(
    "",
    response_model=list[CandidateResponse]
)
def get_candidates(
    db: Session = Depends(get_db)
):

    return service.get_candidates(db)


@router.get(
    "/{candidate_id}",
    response_model=CandidateResponse
)
def get_candidate(
    candidate_id: int,
    db: Session = Depends(get_db)
):

    return service.get_candidate(
        db,
        candidate_id
    )


@router.post("/hire")
def hire(

    request: HireCandidateRequest,

    db: Session = Depends(get_db)

):

    return hire_candidate(

        db,

        request.candidate_id

    )