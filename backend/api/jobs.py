from fastapi import APIRouter
from database import get_all_jobs
from fastapi import HTTPException
from database import get_job_by_id
from pydantic import BaseModel
from typing import Literal
from database import update_job_status

class UpdateStatusRequest(BaseModel):
    status: Literal["pending", "processing", "completed", "failed"]

router = APIRouter()

@router.get("/jobs")
def get_jobs():
    jobs = get_all_jobs()
    return jobs

@router.get("/jobs/{job_id}")
def get_job(job_id):
    job = get_job_by_id(job_id)

    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")

    return job

@router.patch("/jobs/{job_id}/status")
def update_status(job_id, request: UpdateStatusRequest):
    existing_job = get_job_by_id(job_id)

    if existing_job is None:
        raise HTTPException(status_code=404, detail="Job not found")

    update_job_status(job_id, request.status)

    updated_job = get_job_by_id(job_id)

    return updated_job