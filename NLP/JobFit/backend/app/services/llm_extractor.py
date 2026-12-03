import json
from groq import Groq

from backend.app.utils.config import GROQ_API_KEY, GROQ_MODEL


LIST_FIELDS = ["skills", "responsibilities", "benefits"]


FIELD_INSTRUCTIONS = {
    "job_title": "Extract the official job title.",
    "company_name": "Extract the hiring company or organization name.",
    "location": "Extract the job location.",
    "salary": (
        "Extract salary or compensation. Preserve currency and ranges. "
        "Return Negotiable or Competitive only if explicitly stated."
    ),
    "vacancies": "Extract the number of available positions as an integer.",
    "work_mode": (
        "Extract the explicitly stated work arrangement, "
        "such as remote, hybrid, or on-site."
    ),
    "employment_type": (
        "Extract the stated employment type, such as full-time, "
        "part-time, internship, or contractual."
    ),
    "education": "Extract the required educational qualifications.",
    "experience": (
        "Extract required years or duration of professional work experience, "
        "including explicit fresher, entry-level, or no-experience requirements. "
        "Do not put technical skills or responsibilities here. "
        "Return null if no experience requirement is stated."
    ),
    "skills": (
        "Extract only the key, explicitly required technical skills, "
        "programming languages, frameworks, libraries, tools, technologies, "
        "and technical concepts. Return each as a concise, individual skill name. "
        "For example, from 'Strong understanding of Python and ML libraries "
        "(PyTorch, TensorFlow, Scikit-learn)', return "
        "['Python', 'PyTorch', 'TensorFlow', 'Scikit-learn']. "
        "Do not return full descriptive sentences. "
        "Do not include soft skills, personality traits, generic competencies, "
        "responsibilities, or benefits. "
        "Exclude skills listed only under Nice to Have, Preferred, Bonus, "
        "or similar optional sections."
    ),
    "responsibilities": (
        "Extract actual job duties and tasks as complete, individual statements. "
        "Do not split a responsibility at commas. "
        "Do not classify skills, qualifications, or candidate traits as duties."
    ),
    "benefits": "Extract explicitly mentioned employee benefits and perks."
}

def build_extraction_prompt(job_text: str, fields: list[str]) -> str:
    instructions = "\n".join(
        f"- {field}: {FIELD_INSTRUCTIONS[field]}"
        for field in fields
    )

    schema = {
        field: ([] if field in LIST_FIELDS else None)
        for field in fields
    }

    return f"""
You are an accurate job description information extraction system.

Extract ONLY the requested fields using evidence from the job description.

FIELDS TO EXTRACT:
{instructions}

RULES:
1. Never invent or assume information.
2. Return null for missing scalar fields.
3. Return [] for missing list fields.
4. Preserve salary values, currency, and ranges.
5. Return vacancies as an integer or null.
6. Return list fields as arrays of individual items.
7. Skills must be concise individual technical skill names, not sentences.
8. Exclude soft skills and optional Nice-to-Have skills from required skills.
9. Keep each responsibility as one complete task or statement.
10. Do not split responsibilities at commas.
11. If a value is not explicitly mentioned, treat it as missing.
12. Return valid JSON only. No Markdown or explanations.
EXPECTED JSON STRUCTURE:
{json.dumps(schema, indent=2)}

JOB DESCRIPTION:
{job_text}
"""


def groq_extract(job_text: str, missing_fields: list[str]) -> dict:
    if not missing_fields:
        return {}

    if not GROQ_API_KEY:
        raise RuntimeError(
            "GROQ_API_KEY is missing. Please configure backend/.env."
        )

    client = Groq(api_key=GROQ_API_KEY)

    prompt = build_extraction_prompt(job_text, missing_fields)

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "Extract job information accurately. Return JSON only."
                ),
            },
            {"role": "user", "content": prompt},
        ],
        temperature=0,
        max_completion_tokens=3000,
        response_format={"type": "json_object"},
    )

    content = response.choices[0].message.content

    if not content:
        raise RuntimeError("The LLM returned an empty response.")

    return json.loads(content)