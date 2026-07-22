def application_received_template(
    candidate_name,
    job_title
):

    subject = (
        f"Application Received - {job_title}"
    )


    body = f"""
Hello {candidate_name},

Thank you for applying for the {job_title} position.

We have successfully received your application and our  team is currently reviewing your profile.

If your experience matches our requirements, we will contact you with the next steps.

Thank you for your interest.

Regards,
HR Team
"""


    return subject, body



def interview_invitation_template(
    candidate_name,
    job_title,
    interview_date,
    interview_time
):

    subject = (
        f"Interview Invitation - {job_title}"
    )


    body = f"""
Hello {candidate_name},

Congratulations.

We would like to invite you for an interview for the {job_title} position.

Interview Details:

Date:
{interview_date}

Time:
{interview_time}


Please be available at the scheduled time.

We look forward to speaking with you.

Regards,
HR Team
"""


    return subject, body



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