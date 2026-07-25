from typing import TypedDict

from sqlalchemy.orm import Session



class ResumeAgentState(TypedDict):

    db: Session

    application_id: int

    resume_text: str

    candidate_data: dict

    candidate_id: int