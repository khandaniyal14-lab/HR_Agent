from typing import TypedDict

from sqlalchemy.orm import Session


class EmailAgentState(TypedDict):

    db: Session

    gmail_service: object

    processed: int