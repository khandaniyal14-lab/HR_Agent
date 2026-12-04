from .graph import communication_graph



def run_communication_agent(

    db,

    candidate_id: int,

    email_type: str,

    interview_date=None,

    interview_time=None

):

    result = communication_graph.invoke(

        {

            "db": db,
            "email_type": email_type,

            "candidate_id": candidate_id,

            "interview_date": interview_date,

            "interview_time": interview_time,

            "message": ""

        }

    )

    return {"message": result.get("message") or "Email sent"}