from backend.app.schemas.job import JobDescription


def test_job_schema():

    job = JobDescription(
        job_title="Machine Learning Engineer",
        company_name="Example Company",
        location="Dhaka",
        skills=["Python", "PyTorch"],
        responsibilities=["Build ML models"]
    )

    assert job.job_title == "Machine Learning Engineer"
    assert job.company_name == "Example Company"
    assert "Python" in job.skills
    assert job.salary is None
    assert job.benefits == []