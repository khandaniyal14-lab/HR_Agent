from app.candidates.models import Candidate
from app.jobs.models import Job
from .graph import matching_graph



def run_matching_agent(

    db,

    candidate: Candidate,

    job: Job

):

    return matching_graph.invoke(

        {

            "db": db,

            "candidate_id": candidate.id,

            "job_id": job.id,

            "candidate": candidate,

            "job": job,

            "score": 0,

            "reason": "",

            "strengths": "",

            "weaknesses": ""

        }

    )