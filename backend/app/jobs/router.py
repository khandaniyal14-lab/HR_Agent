from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session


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
    tags=["Jobs"]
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