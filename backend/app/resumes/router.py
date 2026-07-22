from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db

from .service import process_resume_by_application


router = APIRouter(
    prefix="/resumes",
    tags=["Resumes"]
)



@router.post(
    "/process/{application_id}"
)
def process_resume(
    application_id: int,
    db: Session = Depends(get_db)
):

    return process_resume_by_application(
        db,
        application_id
    )