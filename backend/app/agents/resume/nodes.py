from app.resumes.service import process_resume_by_application


def extract_resume_node(
    state
):

    candidate = process_resume_by_application(

        state["db"],

        state["application_id"]

    )


    state["resume_text"] = candidate.resume_text

    state["candidate_data"] = candidate

    state["candidate_id"] = candidate.id


    return state