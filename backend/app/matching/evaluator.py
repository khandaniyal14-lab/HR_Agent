import json

from app.core.llm import invoke_llm
from app.resumes.screening import prompt_resume_text, validate_screening



def evaluate_candidate(
    candidate_text: str,
    job_text: str
):

    prompt = f"""

You are an HR AI evaluator.

Compare this candidate resume with the job requirements.
be 100 persent honest and critical in your evaluation.
give a score from 0 to 100, where 100 is a perfect match and 0 is a complete mismatch.
If the score is above 50, include at least one strength and one weakness.
Return ONLY JSON.

Format:

{{
    "score": 0,
    "reason": "",
    "strengths": [],
    "weaknesses": []
}}


JOB:

{job_text}


RESUME:

{prompt_resume_text(candidate_text)}

"""


    response = invoke_llm(
        prompt
    )


    content = response.content.strip()


    if content.startswith("```"):

        content = (
            content
            .replace("```json", "")
            .replace("```", "")
            .strip()
        )


    return validate_screening(json.loads(content))