from app.communication.service import send_interview_email



def send_email_node(

    state

):

    send_interview_email(

        db=state["db"],

        candidate_id=state["candidate_id"],

        interview_date=state.get("interview_date"),

        interview_time=state.get("interview_time")

    )


    state["message"] = "Email sent"


    return state