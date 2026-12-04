from pydantic import BaseModel, Field


class InterviewInvitationRequest(BaseModel):

    candidate_id: int

    interview_date: str

    interview_time: str


class EmailTemplateUpdate(BaseModel):

    subject: str = Field(min_length=1, max_length=180)

    body: str = Field(min_length=1, max_length=5000)


class EmailTemplateResponse(BaseModel):

    kind: str

    subject: str

    body: str

    placeholders: list[str]


