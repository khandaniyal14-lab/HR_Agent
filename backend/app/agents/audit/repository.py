from sqlalchemy.orm import Session

from .models import AuditEmail



def get_active_email(
    db: Session
):

    return (

        db.query(AuditEmail)

        .filter(
            AuditEmail.active == True
        )

        .first()

    )