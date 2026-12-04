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

from app.auth.dependencies import get_current_user
from app.shared.file_storage import ensure_resume_inside_storage

router = APIRouter(
    prefix="/candidates",
    tags=["Candidates"],
    dependencies=[Depends(get_current_user)],
)


@router.get("/people")
def list_people(
    job_id: int,
    db: Session = Depends(get_db),
):
    return service.list_people_for_job(db, job_id)


@router.delete("/people")
def delete_people(
    job_id: int,
    db: Session = Depends(get_db),
):
    return service.delete_people_for_job(db, job_id)


@router.delete("/{candidate_id}/record")
def delete_candidate_record(
    candidate_id: int,
    db: Session = Depends(get_db),
):
    return service.delete_candidate_record(db, candidate_id)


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

    try:
        resume_path = ensure_resume_inside_storage(application.attachment_path)
    except ValueError:
        raise HTTPException(404, "Resume not found")
    if not resume_path.is_file():
        raise HTTPException(404, "Resume not found")

    resume_type = resume_path.suffix.lower()
    return FileResponse(
        resume_path,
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