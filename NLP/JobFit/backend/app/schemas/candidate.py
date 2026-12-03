from pydantic import BaseModel, Field


class CandidateProfile(BaseModel):
    full_name: str

    skills: list[str] = Field(min_length=1)

    experience_years: float | None = Field(
        default=None,
        ge=0
    )

    education: str | None = None

    location: str | None = None

    preferred_work_mode: str | None = None

    preferred_employment_type: str | None = None

    expected_salary_min: float | None = Field(
        default=None,
        ge=0
    )

    expected_salary_max: float | None = Field(
        default=None,
        ge=0
    )