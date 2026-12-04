from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Index
from datetime import datetime

from app.core.database import Base
from sqlalchemy.orm import relationship

class Application(Base):

    __tablename__ = "applications"
    __table_args__ = (
        Index(
            "ix_applications_processing_queue",
            "status",
            "processing_started_at",
            "created_at",
        ),
        Index("ix_applications_job_id", "job_id"),
    )


    id = Column(
        Integer,
        primary_key=True,
        index=True
    )


    job_id = Column(
        Integer,
        ForeignKey("jobs.id"),
        nullable=False
    )


    sender_email = Column(
        String,
        nullable=False
    )


    subject = Column(
        String,
        nullable=False
    )


    body = Column(
        Text,
        nullable=True
    )


    attachment_path = Column(
        String,
        nullable=True
    )

    job = relationship("Job")


    status = Column(
        String,
        default="PENDING"
    )

    processing_started_at = Column(
        DateTime,
        nullable=True
    )

    processing_attempts = Column(
        Integer,
        nullable=False,
        default=0,
        server_default="0",
    )


    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )

    message_id = Column(
        String,
        unique=True,
        nullable=True
    )