import json

from app.core.llm import invoke_llm
from app.resumes.screening import prompt_resume_text, validate_profile, validate_screening


def _load_json(response):
    content = response.content.strip()

    if content.startswith("```"):
        content = (
            content
            .replace("```json", "")
            .replace("```", "")
            .strip()
        )

    return json.loads(content)


def extract_candidate_details(
    resume_text: str
):

    prompt = f"""
You are an expert resume parser.

Extract the following information from the resume.

Rules:
- Summarize each project in a maximum of 2 lines.
- Summarize each work experience in a maximum of 2 lines.
- Always return valid JSON only.
- Never include markdown or ```json fences.
- If a field is missing, return an empty string or an empty list.
- "skills" must always be an array of strings.
- "projects" must always be an array of objects.
- "experience" must always be an array of objects, even if there is only one experience.
- Never return "experience" as an object or a string.

Return this exact JSON structure:

{{
    "name": "",
    "email": "",
    "phone": "",
    "skills": [],
    "projects": [
        {{
            "name": "",
            "summary": ""
        }}
    ],
    "experience": [
        {{
            "company": "",
            "duration": "",
            "summary": ""
        }}
    ]
}}

Resume:

{prompt_resume_text(resume_text)}
"""

    return validate_profile(_load_json(invoke_llm(prompt)))


def extract_candidate_profile_and_score(
    resume_text: str,
    job_text: str,
):

    prompt = f"""
You are an HR resume parser and evaluator.

Read the resume and compare it with the job.
Be critical. Score from 0 to 100.
If the score is above 50, include at least one strength and one weakness.
Return valid JSON only. Never use markdown fences.
Use empty strings or empty lists when data is missing.
"skills", "strengths", and "weaknesses" must be arrays of strings.
"projects" and "experience" must be arrays of objects.

Return this exact JSON structure:

{{
    "name": "",
    "email": "",
    "phone": "",
    "skills": [],
    "projects": [
        {{
            "name": "",
            "summary": ""
        }}
    ],
    "experience": [
        {{
            "company": "",
            "duration": "",
            "summary": ""
        }}
    ],
    "score": 0,
    "reason": "",
    "strengths": [],
    "weaknesses": []
}}

JOB:

{job_text}

RESUME:

{prompt_resume_text(resume_text)}
"""

    return validate_screening(_load_json(invoke_llm(prompt)))