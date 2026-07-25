from .graph import resume_graph



def run_resume_agent(

    db,

    application_id: int

):

    return resume_graph.invoke(

        {

            "db": db,

            "application_id": application_id,

            "resume_text": "",

            "candidate_data": {},

            "candidate_id": None

        }

    )