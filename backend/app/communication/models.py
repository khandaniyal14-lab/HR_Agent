from datetime import datetime

from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    ForeignKey
)

from app.core.database import Base



class CandidateCommunication(Base):

    __tablename__ = "candidate_communications"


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