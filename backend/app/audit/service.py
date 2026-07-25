from sqlalchemy.orm import Session

from app.agents.audit.models import AuditEmail



def save_audit_email(
    db: Session,
    email: str
):

    existing = (
        db.query(AuditEmail)
        .first()
    )


    if existing:

        existing.email = email

        existing.active = True

        db.commit()

        db.refresh(existing)

        return existing


    audit_email = AuditEmail(

        email=email,

        active=True

    )


    db.add(audit_email)

    db.commit()

    db.refresh(audit_email)

    return audit_email



def get_audit_email(
    db: Session
):

    return (
        db.query(AuditEmail)
        .first()
    )