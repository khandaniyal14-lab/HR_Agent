from app.resumes.service import extract_candidate_for_application


def extract_resume_node(state):
    result = extract_candidate_for_application(
        state["db"],
        state["application_id"],
    )
    if result is None:
        raise ValueError(
            f"Application {state['application_id']} does not exist"
        )

    state["candidate_id"] = result["candidate_id"]
    state["candidate_data"] = result
    return state
