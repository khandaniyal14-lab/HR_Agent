from typing import TypedDict
from sqlalchemy.orm import Session

class CommunicationAgentState(TypedDict):

    db: Session

    candidate_id: int

    email_type: str

    interview_date: str | None

    interview_time: str | None

    message: str