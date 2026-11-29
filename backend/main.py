
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel,Field
import uuid
from api.jobs import router
from database import init_db, save_job, get_all_jobs, get_job_by_id, update_job_status

app = FastAPI()
init_db()

app.include_router(router)


class GenerateRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=1000)
    width: int = Field(gt=0, le=2048)
    height: int = Field(gt=0, le=2048)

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






    
    