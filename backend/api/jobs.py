"""
API layer for generation jobs.

Handles HTTP requests/responses, request validation, and status codes.
Delegates business logic to the service layer.
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Literal
from services.jobs_service import create_job, list_jobs, get_job, update_status


router = APIRouter()


# ---------------------------------------------------------------------------
# Request models
# ---------------------------------------------------------------------------

class GenerateRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=1000)
    width: int = Field(gt=0, le=2048)
    height: int = Field(gt=0, le=2048)


class UpdateStatusRequest(BaseModel):
    status: Literal["pending", "processing", "completed", "failed"]


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

@router.post("/generate")
def generate(request: GenerateRequest):
    """Create a new image-generation job."""
    job = create_job(request.prompt, request.width, request.height)
    return job


@router.get("/jobs")
def get_jobs():
    """Retrieve all generation jobs."""
    return list_jobs()


@router.get("/jobs/{job_id}")
def get_job_endpoint(job_id: str):
    """Retrieve a single generation job by ID."""
    job = get_job(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    return job


@router.patch("/jobs/{job_id}/status")
def update_job_status_endpoint(job_id: str, request: UpdateStatusRequest):
    """Update the status of a generation job."""
    updated_job = update_status(job_id, request.status)
    if updated_job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    return updated_job
