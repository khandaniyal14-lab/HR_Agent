from fastapi import APIRouter, Depends, Query

from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.core.database import get_db

from .service import get_dashboard_data
from .schemas import DashboardResponse, DashboardJob
from .service import get_dashboard_jobs
router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"],
    dependencies=[Depends(get_current_user)],
)

@router.get(
    "/jobs",
    response_model=list[DashboardJob]
)
def dashboard_jobs(
    pipeline_limit: int = Query(25, ge=1, le=100),
    candidate_limit: int = Query(25, ge=1, le=100),
    pipeline_offset: int = Query(0, ge=0),
    candidate_offset: int = Query(0, ge=0),
    focus_job_id: int | None = Query(None),
    db: Session = Depends(get_db),
):

    return get_dashboard_jobs(
        db,
        pipeline_limit=pipeline_limit,
        candidate_limit=candidate_limit,
        pipeline_offset=pipeline_offset,
        candidate_offset=candidate_offset,
        focus_job_id=focus_job_id,
    )

@router.get(
    "",
    response_model=DashboardResponse
)
def dashboard(
    db: Session = Depends(get_db)
):

    return get_dashboard_data(
        db
    )