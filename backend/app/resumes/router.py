from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.core.database import get_db

from .service import request_resume_processing


router = APIRouter(
    prefix="/resumes",
    tags=["Resumes"],
    dependencies=[Depends(get_current_user)],
)



@router.post(
    "/process/{application_id}"
)
def process_resume(
    application_id: int,
    db: Session = Depends(get_db)
):

    result = request_resume_processing(
        db,
        application_id
    )
    if result is None:
        return {"message": "Application not found"}
    return result