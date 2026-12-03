from fastapi import FastAPI, HTTPException
from contextlib import asynccontextmanager

from backend.app.schemas.candidate import CandidateProfile
from backend.app.services.candidate_service import (
    save_candidate_profile,
    get_candidate_profile,
)
from backend.app.utils.database import initialize_database

from backend.app.schemas.job import (
    JobExtractionRequest,
    JobExtractionResponse,
)
from backend.app.services.hybrid_extractor import extract_job_hybrid

from fastapi import Request

from backend.app.services.matching_service import MatchingService
from fastapi.staticfiles import StaticFiles

@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_database()

    app.state.matching_service = MatchingService()

    yield


app = FastAPI(
    title="JobFit API",
    description="Hybrid NLP-based job information extraction and matching.",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.post(
    "/api/jobs/extract",
    response_model=JobExtractionResponse,
)
def extract_job(request: JobExtractionRequest):
    try:
        result = extract_job_hybrid(request.job_description)
        return result

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )

    except RuntimeError as error:
        raise HTTPException(
            status_code=503,
            detail=str(error),
        )

    except Exception as e:
        import traceback
        traceback.print_exc()

        raise HTTPException(
            status_code=502,
            detail=str(e)
        )

@app.post("/api/candidates/profile")
def create_or_update_profile(profile: CandidateProfile):
    return save_candidate_profile(profile)


@app.get("/api/candidates/profile")
def retrieve_profile():
    profile = get_candidate_profile()

    if profile is None:
        raise HTTPException(
            status_code=404,
            detail="Candidate profile not found."
        )

    return profile

@app.post("/api/jobs/analyze")
def analyze_job(job: dict, request: Request):

    candidate = get_candidate_profile()

    if candidate is None:
        raise HTTPException(
            status_code=404,
            detail="Please create a candidate profile first."
        )

    # Accept either the extracted job object or the full extraction response.
    job_data = job.get("job", job)

    matching_service = request.app.state.matching_service

    compatibility = matching_service.analyze(
        candidate,
        job_data
    )

    return {
        "job_overview": {
            "job_title": job_data.get("job_title"),
            "company_name": job_data.get("company_name"),
            "vacancies": job_data.get("vacancies"),
            "education": job_data.get("education"),
            "experience": job_data.get("experience"),
            "salary": job_data.get("salary"),
            "location": job_data.get("location"),
            "work_mode": job_data.get("work_mode"),
            "employment_type": job_data.get("employment_type"),
            "benefits": job_data.get("benefits", [])
        },
        "requirements": {
            "skills": job_data.get("skills", []),
            "responsibilities": job_data.get("responsibilities", [])
        },
        "compatibility": compatibility
    }

app.mount(
    "/",
    StaticFiles(directory="frontend", html=True),
    name="frontend"
)