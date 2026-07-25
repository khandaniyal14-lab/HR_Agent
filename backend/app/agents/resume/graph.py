from langgraph.graph import StateGraph, END

from .state import ResumeAgentState
from .nodes import extract_resume_node



builder = StateGraph(
    ResumeAgentState
)


builder.add_node(
    "extract_resume",
    extract_resume_node
)


builder.set_entry_point(
    "extract_resume"
)


builder.add_edge(
    "extract_resume",
    END
)


resume_graph = builder.compile()