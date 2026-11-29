"""
Tests for the AI Creative Studio API.

Verifies all endpoints work correctly through the layered architecture.
Uses FastAPI's TestClient so no real server is needed.
"""

import os
import sys

# Ensure the backend directory is on the path
sys.path.insert(0, os.path.dirname(__file__))

import pytest

# Point the database at a temporary test file before anything imports it
import database
_original_db_path = database.DB_PATH


@pytest.fixture(autouse=True)
def use_test_db(tmp_path):
    """Create a fresh test database for every test."""
    test_db = str(tmp_path / "test_ai_studio.db")
    database.DB_PATH = test_db
    database.init_db()
    yield
    database.DB_PATH = _original_db_path


@pytest.fixture
def client():
    """Provide a TestClient for the FastAPI app."""
    from fastapi.testclient import TestClient
    from main import app
    return TestClient(app)


# ---------------------------------------------------------------------------
# GET /
# ---------------------------------------------------------------------------

class TestHome:
    def test_home_returns_message(self, client):
        response = client.get("/")
        assert response.status_code == 200
        assert response.json() == {"message": "AI Creative Studio API is running"}


# ---------------------------------------------------------------------------
# POST /generate
# ---------------------------------------------------------------------------

class TestGenerate:
    def test_create_job_success(self, client):
        payload = {"prompt": "A sunset over mountains", "width": 512, "height": 512}
        response = client.post("/generate", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["prompt"] == "A sunset over mountains"
        assert data["width"] == 512
        assert data["height"] == 512
        assert data["status"] == "pending"
        assert "job_id" in data

    def test_create_job_empty_prompt_fails(self, client):
        payload = {"prompt": "", "width": 512, "height": 512}
        response = client.post("/generate", json=payload)
        assert response.status_code == 422

    def test_create_job_missing_prompt_fails(self, client):
        payload = {"width": 512, "height": 512}
        response = client.post("/generate", json=payload)
        assert response.status_code == 422

    def test_create_job_width_too_large(self, client):
        payload = {"prompt": "test", "width": 9999, "height": 512}
        response = client.post("/generate", json=payload)
        assert response.status_code == 422

    def test_create_job_height_zero(self, client):
        payload = {"prompt": "test", "width": 512, "height": 0}
        response = client.post("/generate", json=payload)
        assert response.status_code == 422


# ---------------------------------------------------------------------------
# GET /jobs
# ---------------------------------------------------------------------------

class TestGetJobs:
    def test_list_jobs_empty(self, client):
        response = client.get("/jobs")
        assert response.status_code == 200
        assert response.json() == []

    def test_list_jobs_after_create(self, client):
        client.post("/generate", json={"prompt": "test1", "width": 256, "height": 256})
        client.post("/generate", json={"prompt": "test2", "width": 512, "height": 512})
        response = client.get("/jobs")
        assert response.status_code == 200
        jobs = response.json()
        assert len(jobs) == 2


# ---------------------------------------------------------------------------
# GET /jobs/{job_id}
# ---------------------------------------------------------------------------

class TestGetJobById:
    def test_get_existing_job(self, client):
        create_resp = client.post("/generate", json={"prompt": "find me", "width": 128, "height": 128})
        job_id = create_resp.json()["job_id"]

        response = client.get(f"/jobs/{job_id}")
        assert response.status_code == 200
        assert response.json()["prompt"] == "find me"

    def test_get_nonexistent_job_404(self, client):
        response = client.get("/jobs/nonexistent-id")
        assert response.status_code == 404
        assert response.json()["detail"] == "Job not found"


# ---------------------------------------------------------------------------
# PATCH /jobs/{job_id}/status
# ---------------------------------------------------------------------------

class TestUpdateStatus:
    def test_update_status_success(self, client):
        create_resp = client.post("/generate", json={"prompt": "update me", "width": 256, "height": 256})
        job_id = create_resp.json()["job_id"]

        response = client.patch(f"/jobs/{job_id}/status", json={"status": "processing"})
        assert response.status_code == 200
        assert response.json()["status"] == "processing"

    def test_update_status_to_completed(self, client):
        create_resp = client.post("/generate", json={"prompt": "complete me", "width": 256, "height": 256})
        job_id = create_resp.json()["job_id"]

        response = client.patch(f"/jobs/{job_id}/status", json={"status": "completed"})
        assert response.status_code == 200
        assert response.json()["status"] == "completed"

    def test_update_status_to_failed(self, client):
        create_resp = client.post("/generate", json={"prompt": "fail me", "width": 256, "height": 256})
        job_id = create_resp.json()["job_id"]

        response = client.patch(f"/jobs/{job_id}/status", json={"status": "failed"})
        assert response.status_code == 200
        assert response.json()["status"] == "failed"

    def test_update_nonexistent_job_404(self, client):
        response = client.patch("/jobs/nonexistent-id/status", json={"status": "processing"})
        assert response.status_code == 404
        assert response.json()["detail"] == "Job not found"

    def test_update_invalid_status_422(self, client):
        create_resp = client.post("/generate", json={"prompt": "bad status", "width": 256, "height": 256})
        job_id = create_resp.json()["job_id"]

        response = client.patch(f"/jobs/{job_id}/status", json={"status": "invalid_status"})
        assert response.status_code == 422
