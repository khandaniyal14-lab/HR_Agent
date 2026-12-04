from datetime import datetime

from sqlalchemy import (
    Column,
    Index,
    Integer,
    String,
    Text,
    DateTime,
    ForeignKey,
    text,
)

from app.core.database import Base



class CandidateCommunication(Base):

    __tablename__ = "candidate_communications"
    __table_args__ = (
        Index(
            "uq_candidate_application_received",
            "candidate_id",
            unique=True,
            postgresql_where=text(
                "type = 'APPLICATION_RECEIVED' "
                "AND (status IS NULL OR status <> 'DUPLICATE')"
            ),
            sqlite_where=text(
                "type = 'APPLICATION_RECEIVED' "
                "AND (status IS NULL OR status <> 'DUPLICATE')"
            ),
        ),
    )


    id = Column(
        Integer,
        primary_key=True,
        index=True
    )


    candidate_id = Column(
        Integer,
        ForeignKey("candidates.id"),
        nullable=False
    )


    type = Column(
        String,
        nullable=False
    )


    subject = Column(
        String,
        nullable=False
    )


    body = Column(
        Text,
        nullable=False
    )


    status = Column(
        String,
        default="SENT"
    )


    sent_at = Column(
        DateTime,
        default=datetime.utcnow
    )


    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )


class EmailTemplate(Base):

    __tablename__ = "email_templates"

    id = Column(Integer, primary_key=True, index=True)

    kind = Column(String, unique=True, nullable=False)

    subject = Column(String, nullable=False)

    body = Column(Text, nullable=False)