from app.email.service import load_gmail_service
from app.email.listener import process_unread_emails


def load_gmail_node(
    state
):

    gmail_service = load_gmail_service(
        state["db"]
    )


    if gmail_service is None:

        print(
            "No Gmail connection found."
        )

        state["gmail_service"] = None

        return state


    state["gmail_service"] = gmail_service

    return state



def process_emails_node(
    state
):

    if state["gmail_service"] is None:

        return state


    process_unread_emails(

        state["gmail_service"],

        state["db"]

    )


    state["processed"] += 1

    return state