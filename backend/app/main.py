from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse

from app.core.config import settings
from app.core.startup import create_default_user, protect_stored_mail_tokens
from fastapi.middleware.cors import CORSMiddleware
from app.auth.router import router as auth_router
from app.email.router import router as email_router
from starlette.middleware.sessions import SessionMiddleware
from app.jobs.router import router as jobs_router
from app.applications.router import router as applications_router
from app.candidates.router import router as candidates_router
from app.resumes.router import router as resumes_router
from app.matching.router import router as matching_router
from app.dashboard.router import router as dashboard_router
from app.communication.router import router as communication_router
from app.cleanup.router import router as cleanup_router
from app.audit.router import router as audit_router
from app.core.logging import configure_logging
from app.core.paths import FRONTEND_DIST
from app.core.scheduler import start_scheduler, stop_scheduler

configure_logging()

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
        "http://localhost:8000",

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
    protect_stored_mail_tokens()
    start_scheduler()


@app.on_event("shutdown")
def shutdown_event():
    stop_scheduler()


def _dist_file(relative_path: str) -> Path | None:
    root = FRONTEND_DIST.resolve()
    candidate = (root / relative_path).resolve()
    if candidate.is_file() and (candidate == root or root in candidate.parents):
        return candidate
    return None


@app.get("/")
def root():
    index = _dist_file("index.html")
    if index is not None:
        return FileResponse(index)
    return {"message": "HR AI Agent API Running"}


@app.get("/{resource_path:path}")
def desktop_ui(resource_path: str):
    index = _dist_file("index.html")
    if index is None:
        return {"message": "HR AI Agent API Running"}
    asset = _dist_file(resource_path)
    if asset is not None:
        return FileResponse(asset)
    return FileResponse(index)