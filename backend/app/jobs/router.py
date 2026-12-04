from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session


from app.auth.dependencies import get_current_user
from app.core.database import get_db
from app.jobs.service import close_job
from . import service
from .schemas import (
    JobCreate,
    JobUpdate,
    JobResponse,
    CloseJobRequest
)


router = APIRouter(
    prefix="/jobs",
    tags=["Jobs"],
    dependencies=[Depends(get_current_user)],
)



@router.post(
    "",
    response_model=JobResponse
)
def create_job(
    data: JobCreate,
    db: Session = Depends(get_db)
):

    return service.create_job(
        db,
        data
    )



@router.get(
    "",
    response_model=list[JobResponse]
)
def get_jobs(
    db: Session = Depends(get_db)
):

    return service.get_jobs(db)



@router.get(
    "/{job_id}",
    response_model=JobResponse
)
def get_job(
    job_id:int,
    db:Session = Depends(get_db)
):

    job = service.get_job(
        db,
        job_id
    )


    if not job:
        raise HTTPException(
            404,
            "Job not found"
        )


    return job


@router.post("/{job_id}/resume")
async def upload_resume(
    job_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    data = await file.read(service.MAX_RESUME_BYTES + 1)
    if len(data) > service.MAX_RESUME_BYTES:
        raise HTTPException(status_code=413, detail="Resume must be under 10 MB")
    return service.save_manual_resume(db, job_id, file.filename or "", data)



@router.put("/{job_id}")
def update_job_endpoint(
    job_id: int,
    data: JobUpdate,
    db: Session = Depends(get_db)
):

    if data.status == "CLOSED":
        return close_job(
            db,
            job_id
        )

    job = service.update_job(
        db,
        job_id,
        data
    )

    if not job:
        raise HTTPException(
            404,
            "Job not found"
        )

    return job


@router.delete(
    "/{job_id}"
)

def delete_job(
    job_id:int,
    db:Session=Depends(get_db)
):

    result = service.delete_job(
        db,
        job_id
    )


    if not result:

        raise HTTPException(
            404,
            "Job not found"
        )


    return {
        "message":"Job deleted"
    }