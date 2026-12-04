from app.resumes.service import score_existing_candidate


def evaluate_match_node(state):
    result = score_existing_candidate(
        state["db"],
        state["candidate"],
        state["job"],
    )
    if result:
        state["score"] = result.score
        state["reason"] = result.reason
        state["strengths"] = result.strengths
        state["weaknesses"] = result.weaknesses
    return state
