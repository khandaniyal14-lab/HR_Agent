from fastapi import APIRouter, Depends

from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.core.database import get_db

from .schemas import (
    AuditEmailCreate,
    AuditEmailResponse
)

from .service import (
    save_audit_email,
    get_audit_email
)


router = APIRouter(
    prefix="/audit",
    tags=["Audit"],
    dependencies=[Depends(get_current_user)],
)


@router.post(
    "/email",
    response_model=AuditEmailResponse
)
def create_audit_email(

    data: AuditEmailCreate,

    db: Session = Depends(get_db)

):

    return save_audit_email(

        db,

        data.email

    )


@router.get(
    "/email",
    response_model=AuditEmailResponse | None
)
def read_audit_email(

    db: Session = Depends(get_db)

):

    return get_audit_email(
        db
    )