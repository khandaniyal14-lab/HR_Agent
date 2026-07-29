



def router_node(state):

    return state


def route_email(state):

    return state["email_type"]


from app.communication.service import send_application_received_email




def application_node(state):

    candidate = (
        state["db"]
        .query(Candidate)
        .filter(
            Candidate.id == state["candidate_id"]
        )
        .first()
    )


    if not candidate:
        raise Exception("Candidate not found")


    send_application_received_email(
        db=state["db"],
        candidate=candidate
    )


    state["message"] = "Application email sent"

    return state


from app.communication.service import send_interview_email

def interview_node(state):

    send_interview_email(
        db=state["db"],
        candidate_id=state["candidate_id"],
        interview_date=state["interview_date"],
        interview_time=state["interview_time"]
    )

    state["message"] = "Interview email sent"

    return state


from app.communication.service import send_rejection_email
from app.candidates.models import Candidate


def rejection_node(state):

    candidate = (
        state["db"]
        .query(Candidate)
        .filter(
            Candidate.id == state["candidate_id"]
        )
        .first()
    )


    if not candidate:
        raise Exception("Candidate not found")


    send_rejection_email(
        db=state["db"],
        candidate=candidate
    )


    state["message"] = "Rejection email sent"

    return state