
from fastapi import FastAPI
from pydantic import BaseModel
import uuid
from database import init_db, save_job, get_all_jobs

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


@app.get("/jobs")
def get_jobs():
    jobs = get_all_jobs()
    return jobs
