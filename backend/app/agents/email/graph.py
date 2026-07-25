from langgraph.graph import StateGraph
from langgraph.graph import END

from .state import EmailAgentState
from .nodes import (
    load_gmail_node,
    process_emails_node
)


builder = StateGraph(
    EmailAgentState
)


builder.add_node(
    "load_gmail",
    load_gmail_node
)

builder.add_node(
    "process_emails",
    process_emails_node
)


builder.set_entry_point(
    "load_gmail"
)

builder.add_edge(
    "load_gmail",
    "process_emails"
)

builder.add_edge(
    "process_emails",
    END
)


email_graph = builder.compile()