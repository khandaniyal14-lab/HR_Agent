from app.jobs.models import Job
from app.matching.repository import get_job_rankings
from app.agents.audit.repository import get_active_email
from app.candidates.models import Candidate
from app.applications.models import Application
from app.communication.gmail_sender import send_email

def generate_report_node(
    state
):

    db = state["db"]


    job = (
        db.query(Job)
        .filter(
            Job.id == state["job_id"]
        )
        .first()
    )


    if not job:
        raise Exception(
            "Job not found"
        )


    total_applicants = (
        db.query(Application)
        .filter(
            Application.job_id == state["job_id"]
        )
        .count()
    )


    hired_candidates = (
        db.query(Candidate)
        .join(
            Application,
            Candidate.application_id == Application.id
        )
        .filter(
            Application.job_id == state["job_id"],
            Candidate.status == "HIRED"
        )
        .count()
    )


    rankings = get_job_rankings(

        db,

        state["job_id"]

    )[:10]


    report = f"""
Job Title:
{job.title}


Total Applicants:
{total_applicants}


Total Hired Candidates:
{hired_candidates}


Top Candidates

"""


    for index, candidate_score in enumerate(

        rankings,

        start=1

    ):

        candidate = candidate_score.candidate


        report += f"""

{index}. {candidate.name}

Email:
{candidate.email}

Score:
{candidate_score.score}

Reason:
{candidate_score.reason}

"""


    state["report"] = report

    state["total_applicants"] = total_applicants

    state["hired_candidates"] = hired_candidates

    state["top_candidates"] = rankings


    print(
        "Audit report generated successfully."
    )


    return state

def send_report_node(
    state
):

    db = state["db"]


    audit_email = get_active_email(
        db
    )


    if not audit_email:

        print(
            "No audit email configured."
        )

        return state


    send_email(

        db,

        audit_email.email,

        "Recruitment Audit Report",

        state["report"]

    )


    state["recipient"] = audit_email.email

    state["sent"] = True

    print("Audit report sent successfully.")
    return state