from .graph import email_graph


def run_email_agent(
    db
):

    return email_graph.invoke(

        {

            "db": db,

            "gmail_service": None,

            "processed": 0

        }

    )