from sqlalchemy import Column, Integer, String, Boolean

from app.core.database import Base


class AuditEmail(Base):

    __tablename__ = "audit_emails"


    id = Column(
        Integer,
        primary_key=True,
        index=True
    )


    email = Column(
        String,
        unique=True,
        nullable=False
    )


    active = Column(
        Boolean,
        default=True
    )