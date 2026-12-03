
from backend.app.services.rule_extractor import extract_job_information


def test_structured_job_extraction():

    text = """
    Job Title: Software Engineer
    Company: ABC Technologies
    Location: Dhaka, Bangladesh
    Salary: BDT 40,000 - 60,000
    Vacancies: 2
    Experience: 2 years

    Required Skills:
    - Software Development
    - Python
    - Problem Solving
    - Communication

    Responsibilities:
    - Develop applications
    - Maintain software

    Benefits:
    - Health insurance
    - Paid leave
    """

    result = extract_job_information(text)

    assert result.job_title == "Software Engineer"
    assert result.company_name == "ABC Technologies"
    assert result.vacancies == 2

    assert "Software Development" in result.skills
    assert "Problem Solving" in result.skills

    assert len(result.responsibilities) == 2
    assert len(result.benefits) == 2


def test_unstructured_skills():

    text = """
    We need a developer with Python knowledge
    and good communication skills.
    """

    result = extract_job_information(text)

    assert result.skills == []
