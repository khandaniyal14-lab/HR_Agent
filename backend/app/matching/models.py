from datetime import datetime

from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, Text

from app.core.database import Base


from sqlalchemy.orm import relationship


class CandidateScore(Base):

    __tablename__ = "candidate_scores"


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


    job_id = Column(
        Integer,
        ForeignKey("jobs.id"),
        nullable=False
    )


    score = Column(
        Float,
        nullable=False
    )


    reason = Column(
        Text,
        nullable=True
    )


    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )


    strengths = Column(
        Text,
        nullable=True
    )


    weaknesses = Column(
        Text,
        nullable=True
    )


    candidate = relationship(
        "Candidate",
        back_populates="scores"
    )


    job = relationship(
        "Job"
    )