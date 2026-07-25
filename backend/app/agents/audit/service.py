from .graph import audit_graph


def run_audit_agent(

    db,

    job_id: int,

    recipient: str

):

    return audit_graph.invoke(

        {

            "db": db,

            "job_id": job_id,

            "report": "",

            "recipient": recipient,

            "sent": False

        }

    )