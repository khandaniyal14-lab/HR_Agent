from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy import JSON
from app.core.database import Base
from sqlalchemy.orm import relationship

class Candidate(Base):

    __tablename__ = "candidates"


    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    scores = relationship(
        "CandidateScore",
        back_populates="candidate",
        cascade="all, delete-orphan"
    )


    application_id = Column(
        Integer,
        ForeignKey("applications.id"),
        nullable=False,
        unique=True
    )

    status = Column(
        String,
        nullable=True,
        default="PENDING"
    )
    


    name = Column(
        String,
        nullable=True
    )


    email = Column(
        String,
        nullable=True
    )


    phone = Column(
        String,
        nullable=True
    )


    resume_text = Column(
        Text,
        nullable=False
    )


    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )

    skills = Column(
        Text,
        nullable=True
    )

    projects = Column(
        Text,
        nullable=True
    )


    experience = Column(
        Text,
        nullable=True
    )

    embedding = Column(
    JSON,
    nullable=True
    )

    application = relationship("Application")
