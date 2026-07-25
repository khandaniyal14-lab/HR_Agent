from .graph import matching_graph



def run_matching_agent(

    db,

    candidate_id: int,

    job_id: int

):

    return matching_graph.invoke(

        {

            "db": db,

            "candidate_id": candidate_id,

            "job_id": job_id,

            "score": 0,

            "reason": "",

            "strengths": "",

            "weaknesses": ""

        }

    )