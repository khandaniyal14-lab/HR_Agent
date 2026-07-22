import json

from app.core.llm import llm


def extract_candidate_details(
    resume_text: str
):

    prompt = f"""
You are an expert resume parser.

Extract the following fields from the resume.
summarize each project in 2 lines each.
summarize the experience alongside the company name and duration in 2 lines.

Return ONLY valid JSON.

{{
    "name": "",
    "email": "",
    "phone": "",
    "skills": [],
    "projects": [],
    "experience": ""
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