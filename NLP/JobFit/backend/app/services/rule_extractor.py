import re
from backend.app.schemas.job import JobDescription

FIELD_PATTERNS = {
    "job_title": [r"job title", r"position", r"job role"],
    "company_name": [r"company", r"organization", r"employer"],
    "location": [r"job location", r"work location", r"location"],
    "salary": [r"salary", r"compensation", r"pay range"],
    "vacancies": [
        r"vacancies", r"number of openings",
        r"positions available", r"openings"
    ],
    "work_mode": [r"work mode", r"work arrangement", r"work type"],
    "employment_type": [
        r"employment type", r"job type", r"employment status"
    ],
    "education": [
        r"education", r"educational qualification",
        r"academic qualification", r"degree"
    ],
    "experience": [
        r"experience", r"work experience", r"years of experience"
    ],
}

SECTION_PATTERNS = {
    "responsibilities": [
        r"key responsibilities",
        r"job responsibilities",
        r"responsibilities",
        r"job duties"
    ],
    "benefits": [
        r"employee benefits",
        r"company benefits",
        r"benefits",
        r"perks",
        r"what we offer"
    ],
}



def extract_labeled_field(text, labels):
    if not isinstance(text, str) or not text.strip():
        return None

    labels_pattern = "|".join(re.escape(label) for label in labels)
    pattern = rf"(?im)^\s*(?:{labels_pattern})\s*:\s*(.+)$"

    match = re.search(pattern, text)
    return match.group(1).strip() if match else None


def extract_section(text, headings):
    if not isinstance(text, str) or not text.strip():
        return []

    headings_pattern = "|".join(
        re.escape(h) for h in headings
    )

    heading_pattern = (
        rf"(?im)^\s*(?:\*\*)?(?:{headings_pattern})"
        rf"(?:\*\*)?\s*:?\s*$"
    )

    match = re.search(heading_pattern, text)

    if not match:
        return []

    remaining_text = text[match.end():]

    next_section = re.search(
        r"(?im)^\s*(?:\*\*)?[A-Z][A-Za-z /&()'-]{2,50}"
        r"(?:\*\*)?\s*:?\s*$",
        remaining_text
    )

    if next_section:
        remaining_text = remaining_text[:next_section.start()]

    items = []

    for line in remaining_text.splitlines():
        line = re.sub(
            r"^\s*[-*•\d.)]+\s*",
            "",
            line
        ).strip()

        line = line.strip("*").strip()

        if line:
            items.append(line.rstrip("."))

    return items


def extract_job_information(text: str) -> JobDescription:
    data = {}

    for field, labels in FIELD_PATTERNS.items():
        value = extract_labeled_field(text, labels)

        if field == "vacancies" and value:
            number = re.search(r"\d+", value)
            value = int(number.group()) if number else None

        data[field] = value

    # Skills are extracted by the LLM, not regex.
    data["skills"] = []

    for field, headings in SECTION_PATTERNS.items():
        data[field] = extract_section(text, headings)

    return JobDescription(**data)