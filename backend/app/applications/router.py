from fastapi import APIRouter, Depends

from sqlalchemy.orm import Session

from app.core.database import get_db

from . import service

from .schemas import (
    ApplicationCreate,
    ApplicationResponse
)



router = APIRouter(
    prefix="/applications",
    tags=["Applications"]
)



@router.post(
    "",
    response_model=ApplicationResponse
)
def create_application(
    data:ApplicationCreate,
    db:Session=Depends(get_db)
):

    return service.create_application(
        db,
        data
    )



@router.get(
    "",
    response_model=list[ApplicationResponse]
)
def get_applications(
    db:Session=Depends(get_db)
):

    return service.get_applications(db)