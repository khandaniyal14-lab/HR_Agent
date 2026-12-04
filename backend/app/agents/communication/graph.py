from langgraph.graph import StateGraph, END
from .nodes import (
    router_node,
    route_email,
    interview_node,
    rejection_node
)
from .state import CommunicationAgentState


builder = StateGraph(CommunicationAgentState)

builder.add_node("router", router_node)

builder.add_node(
    "interview",
    interview_node
)

builder.add_node(
    "rejection",
    rejection_node
)

builder.set_entry_point("router")

builder.add_conditional_edges(
    "router",
    route_email,
    {
        "interview": "interview",
        "rejection": "rejection"
    }
)

builder.add_edge(
    "interview",
    END
)

builder.add_edge(
    "rejection",
    END
)

communication_graph = builder.compile()