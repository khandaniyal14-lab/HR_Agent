import json

from app.core.llm import llm



def evaluate_candidate(
    candidate_text: str,
    job_text: str
):

    prompt = f"""

You are an HR AI evaluator.

Compare this candidate resume with the job requirements.
be 100 persent honest and critical in your evaluation.
give a score from 0 to 100, where 100 is a perfect match and 0 is a complete mismatch.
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

{candidate_text}

"""


    response = llm.invoke(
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


    return json.loads(content)