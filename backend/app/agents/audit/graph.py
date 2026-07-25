from langgraph.graph import StateGraph, END

from .state import AuditAgentState

from .nodes import (
    generate_report_node,
    send_report_node
)


builder = StateGraph(
    AuditAgentState
)


builder.add_node(
    "generate_report",
    generate_report_node
)

builder.add_node(
    "send_report",
    send_report_node
)


builder.set_entry_point(
    "generate_report"
)


builder.add_edge(
    "generate_report",
    "send_report"
)

builder.add_edge(
    "send_report",
    END
)


audit_graph = builder.compile()