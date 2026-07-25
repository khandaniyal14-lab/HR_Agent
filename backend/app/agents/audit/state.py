from typing import TypedDict

from sqlalchemy.orm import Session


class AuditAgentState(TypedDict):

    db: Session

    job_id: int

    report: str

    recipient: str

    sent: bool