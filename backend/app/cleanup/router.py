from fastapi import APIRouter, Depends

from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.core.database import get_db

from app.cleanup.service import delete_job_data



router = APIRouter(
    prefix="/cleanup",
    tags=["Cleanup"],
    dependencies=[Depends(get_current_user)],
)



@router.delete("/job/{job_id}")
def delete_job(

    job_id: int,

    db: Session = Depends(get_db)

):

    return delete_job_data(

        db,

        job_id

    )