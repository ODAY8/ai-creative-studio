"""
AI Creative Studio — FastAPI application entry point.

Sets up the app, initializes the database, and includes routers.
"""

from fastapi import FastAPI
from database import init_db
from api.jobs import router

app = FastAPI()
init_db()

app.include_router(router)


@app.get("/")
def home():
    return {"message": "AI Creative Studio API is running"}
