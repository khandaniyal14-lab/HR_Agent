import json

from app.core.llm import llm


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

{resume_text}
"""

    response = llm.invoke(prompt)

    content = response.content.strip()

    if content.startswith("```"):
        content = (
            content
            .replace("```json", "")
            .replace("```", "")
            .strip()
        )

    print("Extracted JSON:", content)

    return json.loads(content)