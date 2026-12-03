from backend.app.schemas.job import JobDescription
from backend.app.services.preprocessing import clean_job_description
from backend.app.services.rule_extractor import extract_job_information
from backend.app.services.llm_extractor import groq_extract, LIST_FIELDS

def get_missing_fields(job_data: dict) -> list[str]:
    missing = []

    for field, value in job_data.items():
        if field in LIST_FIELDS:
            if not value:
                missing.append(field)

        elif value is None or (
            isinstance(value, str) and not value.strip()
        ):
            missing.append(field)

    return missing


def merge_job_information(
    regex_data: dict,
    llm_data: dict
) -> JobDescription:

    merged = regex_data.copy()

    for field, value in llm_data.items():
        if field not in merged:
            continue

        if field in LIST_FIELDS:
            if not merged[field] and value:
                merged[field] = value

        else:
            if merged[field] is None and value is not None:
                merged[field] = value

    return JobDescription(**merged)


def extract_job_hybrid(job_text: str) -> dict:
    cleaned_text = clean_job_description(job_text)

    if not cleaned_text:
        raise ValueError("Job description cannot be empty.")

    regex_result = extract_job_information(cleaned_text)
    regex_data = regex_result.model_dump()

    missing_fields = get_missing_fields(regex_data)

    llm_data = groq_extract(cleaned_text, missing_fields)

    final_result = merge_job_information(regex_data, llm_data)

    if not missing_fields:
        extraction_method = "Regex Only"
    elif len(missing_fields) == len(regex_data):
        extraction_method = "LLM Only"
    else:
        extraction_method = "Hybrid (Regex + LLM)"

    return {
        "job": final_result,
        "extraction_method": extraction_method,
        "regex_fields_count": len(regex_data) - len(missing_fields),
        "llm_fields_count": len(missing_fields),
        "unresolved_fields": get_missing_fields(final_result.model_dump()),
    }