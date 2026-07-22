from pydantic import BaseModel


class InterviewInvitationRequest(BaseModel):

    candidate_id: int

    interview_date: str

    interview_time: str


