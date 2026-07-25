from langgraph.graph import StateGraph, END

from .state import MatchingAgentState
from .nodes import evaluate_match_node



builder = StateGraph(
    MatchingAgentState
)



builder.add_node(
    "evaluate_match",
    evaluate_match_node
)



builder.set_entry_point(
    "evaluate_match"
)



builder.add_edge(
    "evaluate_match",
    END
)



matching_graph = builder.compile()