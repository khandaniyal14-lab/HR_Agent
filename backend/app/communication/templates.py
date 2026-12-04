REGISTRATION_SUBJECT = "Application Received - {job_title}"

REGISTRATION_BODY = """Hello {candidate_name},

Thank you for applying for the {job_title} position.

We have successfully received your application and our team is currently reviewing your profile.

If your experience matches our requirements, we will contact you with the next steps.

Thank you for your interest.

Regards,
HR Team"""

SCHEDULE_SUBJECT = "Interview Invitation - {job_title}"

SCHEDULE_BODY = """Hello {candidate_name},

Congratulations.

We would like to invite you for an interview for the {job_title} position.

Interview details:

Date: {interview_date}
Time: {interview_time}

Please be available at the scheduled time.

We look forward to speaking with you.

Regards,
HR Team"""

TEMPLATE_DEFAULTS = {
    "REGISTRATION": {
        "subject": REGISTRATION_SUBJECT,
        "body": REGISTRATION_BODY,
        "placeholders": ["candidate_name", "job_title"],
    },
    "SCHEDULE": {
        "subject": SCHEDULE_SUBJECT,
        "body": SCHEDULE_BODY,
        "placeholders": [
            "candidate_name",
            "job_title",
            "interview_date",
            "interview_time",
        ],
    },
}


def render_template(subject, body, values):
    rendered_subject = subject or ""
    rendered_body = body or ""
    for key, value in values.items():
        token = "{" + key + "}"
        safe = "" if value is None else str(value)
        rendered_subject = rendered_subject.replace(token, safe)
        rendered_body = rendered_body.replace(token, safe)
    return rendered_subject.strip(), rendered_body.strip()


def application_received_template(
    candidate_name,
    job_title
):
    return render_template(
        REGISTRATION_SUBJECT,
        REGISTRATION_BODY,
        {
            "candidate_name": candidate_name,
            "job_title": job_title,
        },
    )



def interview_invitation_template(
    candidate_name,
    job_title,
    interview_date,
    interview_time
):
    return render_template(
        SCHEDULE_SUBJECT,
        SCHEDULE_BODY,
        {
            "candidate_name": candidate_name,
            "job_title": job_title,
            "interview_date": interview_date,
            "interview_time": interview_time,
        },
    )



def rejection_template(
    candidate_name,
    job_title
):

    subject = (
        f"Update Regarding Your Application - {job_title}"
    )


    body = f"""
Hello {candidate_name},

Thank you for your interest in the {job_title} position.

After careful consideration, we have decided to move forward with another candidate whose experience more closely matches our current requirements.

We appreciate the time and effort you invested in the application process.

We encourage you to apply for future opportunities with us.

We wish you all the best.

Regards,
HR Team
"""


    return subject, body