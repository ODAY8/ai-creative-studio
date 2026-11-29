"""
Service layer for generation jobs.

Handles business logic and coordinates database operations.
No HTTP/FastAPI dependencies — returns plain data or None.
"""

import uuid
from database import save_job, get_all_jobs, get_job_by_id, update_job_status


VALID_STATUSES = {"pending", "processing", "completed", "failed"}


def create_job(prompt: str, width: int, height: int) -> dict:
    """Create a new generation job and persist it."""
    job_id = str(uuid.uuid4())
    status = "pending"

    save_job(job_id, prompt, width, height, status)

    return {
        "job_id": job_id,
        "prompt": prompt,
        "width": width,
        "height": height,
        "status": status,
    }


def list_jobs() -> list[dict]:
    """Return all generation jobs."""
    return get_all_jobs()


def get_job(job_id: str) -> dict | None:
    """Return a single job by ID, or None if not found."""
    return get_job_by_id(job_id)


def update_status(job_id: str, status: str) -> dict | None:
    """
    Update a job's status.

    Returns the updated job dict, or None if the job doesn't exist.
    """
    existing = get_job_by_id(job_id)
    if existing is None:
        return None

    update_job_status(job_id, status)
    return get_job_by_id(job_id)
