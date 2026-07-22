from fastapi import APIRouter, Depends

from sqlalchemy.orm import Session

from app.core.database import get_db

from .service import get_dashboard_data
from .schemas import DashboardResponse, DashboardJob
from .service import get_dashboard_jobs
router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"]
)

@router.get(
    "/jobs",
    response_model=list[DashboardJob]
)
def dashboard_jobs(
    db: Session = Depends(get_db)
):

    return get_dashboard_jobs(
        db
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