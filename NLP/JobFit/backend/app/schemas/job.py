from typing import Literal

from pydantic import BaseModel, Field


class JobDescription(BaseModel):
    job_title: str | None = None
    company_name: str | None = None
    location: str | None = None
    salary: str | None = None
    vacancies: int | None = None
    work_mode: str | None = None
    employment_type: str | None = None
    education: str | None = None
    experience: str | None = None

    skills: list[str] = Field(default_factory=list)
    responsibilities: list[str] = Field(default_factory=list)
    benefits: list[str] = Field(default_factory=list)


class JobExtractionRequest(BaseModel):
    job_description: str = Field(min_length=1)


class JobExtractionResponse(BaseModel):
    job: JobDescription
    extraction_method: Literal[
        "Regex Only",
        "LLM Only",
        "Hybrid (Regex + LLM)"
    ]
    regex_fields_count: int
    llm_fields_count: int
    unresolved_fields: list[str]