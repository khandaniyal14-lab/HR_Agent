from fastapi import APIRouter, Depends

from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.core.database import get_db

from . import service
from .schemas import CandidateScoreResponse



router = APIRouter(
    prefix="/matching",
    tags=["Matching"],
    dependencies=[Depends(get_current_user)],
)



@router.get(
    "/jobs/{job_id}/ranking",
    response_model=list[CandidateScoreResponse]
)
def get_ranking(
    job_id: int,
    db: Session = Depends(get_db)
):

    return service.get_candidate_rankings(
        db,
        job_id
    )