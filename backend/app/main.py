from fastapi import FastAPI

from app.core.config import settings
from app.core.startup import create_default_user
from fastapi.middleware.cors import CORSMiddleware
from app.auth.router import router as auth_router
from app.email.router import router as email_router
from starlette.middleware.sessions import SessionMiddleware
from app.jobs.router import router as jobs_router
from app.applications.router import router as applications_router
from app.email.worker import start_email_worker
from app.candidates.router import router as candidates_router
from app.resumes.router import router as resumes_router
from app.resumes.worker import start_resume_worker
from app.matching.worker import start_matching_worker
from app.matching.router import router as matching_router
from app.dashboard.router import router as dashboard_router
from app.communication.router import router as communication_router
from app.cleanup.router import router as cleanup_router
from app.audit.router import router as audit_router

app = FastAPI(
    title=settings.APP_NAME
)

app.add_middleware(
    SessionMiddleware,
    secret_key=settings.secret_key,
    same_site="lax",
    https_only=False,
    max_age=3600
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",

    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=[
        "X-Resume-Type"
    ]
)

app.include_router(auth_router)
app.include_router(email_router)
app.include_router(jobs_router)
app.include_router(applications_router)
app.include_router(candidates_router)
app.include_router(resumes_router)
app.include_router(matching_router)
app.include_router(dashboard_router)
app.include_router(communication_router)
app.include_router(cleanup_router)
app.include_router(audit_router)
@app.on_event("startup")
def startup_event():

    create_default_user()
    start_email_worker()
    start_resume_worker()
    start_matching_worker()


@app.get("/")
def root():

    return {
        "message":
        "HR AI Agent API Running"
    }