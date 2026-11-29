
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uuid
from database import init_db, save_job, get_all_jobs, get_job_by_id, update_job_status
from typing import Literal

app = FastAPI()
init_db()



class GenerateRequest(BaseModel):
    prompt: str
    width: int
    height: int

@app.get("/")
def home():
    return {"message": "AI Creative Studio API is running"}




@app.post("/generate")
def generate(request: GenerateRequest):
    job_id = str(uuid.uuid4())

    save_job(
        job_id,
        request.prompt,
        request.width,
        request.height,
        "pending"
    )

    return {
        "job_id": job_id,
        "prompt": request.prompt,
        "width": request.width,
        "height": request.height,
        "status": "pending"
    }
class UpdateStatusRequest(BaseModel):
  status: Literal["pending", "processing", "completed", "failed"]



@app.get("/jobs/{job_id}")
def get_job(job_id):
    job = get_job_by_id(job_id)

    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")

    return job
@app.patch("/jobs/{job_id}/status")
def update_status(job_id, request: UpdateStatusRequest):
    existing_job = get_job_by_id(job_id)

    if existing_job is None:
        raise HTTPException(status_code=404, detail="Job not found")

    update_job_status(job_id, request.status)

    updated_job = get_job_by_id(job_id)

    return updated_job
    
    