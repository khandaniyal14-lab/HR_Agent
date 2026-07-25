from langgraph.graph import StateGraph, END

from .state import CommunicationAgentState
from .nodes import send_email_node



builder = StateGraph(
    CommunicationAgentState
)



builder.add_node(

    "send_email",

    send_email_node

)



builder.set_entry_point(

    "send_email"

)



builder.add_edge(

    "send_email",

    END

)



communication_graph = builder.compile()