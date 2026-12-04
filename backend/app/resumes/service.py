from sqlalchemy.orm import Session

from app.applications.models import Application
from app.candidates.models import Candidate
from app.jobs.models import Job
from app.matching.models import CandidateScore
from app.resumes.extractor import clean_text, extract_resume_text
from app.resumes.screening import clip_resume_text
from app.resumes.parser import (
    extract_candidate_details,
    extract_candidate_profile_and_score,
)


def _candidate_from_details(application: Application, text: str, details: dict):
    projects = "\n\n".join(
        f"{clean_text(project.get('name') or '')}: {clean_text(project.get('summary') or '')}"
        for project in details.get("projects", [])
        if isinstance(project, dict)
    )
    experience = "\n\n".join(
        f"{clean_text(item.get('company') or '')} ({clean_text(item.get('duration') or '')}): {clean_text(item.get('summary') or '')}"
        for item in details.get("experience", [])
        if isinstance(item, dict)
    )
    return Candidate(
        application_id=application.id,
        name=clean_text(details.get("name")),
        email=clean_text(details.get("email")),
        phone=clean_text(details.get("phone")),
        skills=_joined(details.get("skills")) if isinstance(details.get("skills"), list) else clean_text(details.get("skills")),
        projects=projects,
        experience=experience,
        resume_text=clean_text(text),
    )


def extract_candidate_for_application(
    db: Session,
    application_id: int,
):
    application = (
        db.query(Application)
        .filter(Application.id == application_id)
        .with_for_update()
        .first()
    )
    if not application:
        return None

    candidate = (
        db.query(Candidate)
        .filter(Candidate.application_id == application.id)
        .first()
    )
    if candidate:
        return {
            "application_id": application.id,
            "candidate_id": candidate.id,
            "status": application.status,
        }

    text = clip_resume_text(extract_resume_text(application.attachment_path))
    details = extract_candidate_details(text)
    candidate = _candidate_from_details(application, text, details)
    db.add(candidate)
    db.commit()
    db.refresh(candidate)
    return {
        "application_id": application.id,
        "candidate_id": candidate.id,
        "status": application.status,
    }


def score_existing_candidate(
    db: Session,
    candidate: Candidate,
    job: Job,
):
    from app.matching.evaluator import evaluate_candidate

    existing = (
        db.query(CandidateScore)
        .filter(
            CandidateScore.candidate_id == candidate.id,
            CandidateScore.job_id == job.id,
        )
        .first()
    )
    if existing is None:
        existing = _save_score(
            db,
            candidate,
            job,
            evaluate_candidate(candidate.resume_text or "", _job_text(job)),
        )
    application = db.get(Application, candidate.application_id)
    if application is not None:
        application.status = "PROCESSED"
        application.processing_started_at = None
    db.commit()
    db.refresh(existing)
    return existing


def create_candidate_from_resume(
    db: Session,
    application: Application,
):
    text = clip_resume_text(extract_resume_text(application.attachment_path))
    details = extract_candidate_details(text)

    projects = "\n\n".join(
        f"{clean_text(project.get('name') or '')}: {clean_text(project.get('summary') or '')}"
        for project in details.get("projects", [])
    )
    experience = "\n\n".join(
        f"{clean_text(item.get('company') or '')} ({clean_text(item.get('duration') or '')}): {clean_text(item.get('summary') or '')}"
        for item in details.get("experience", [])
    )

    candidate = Candidate(
        application_id=application.id,
        name=clean_text(details.get("name")),
        email=clean_text(details.get("email")),
        phone=clean_text(details.get("phone")),
        skills=", ".join(
            clean_text(skill)
            for skill in details.get("skills", [])
            if isinstance(skill, str)
        ),
        projects=projects,
        experience=experience,
        resume_text=clean_text(text),
    )
    db.add(candidate)
    application.status = "PROCESSED"
    application.processing_started_at = None
    db.commit()
    db.refresh(candidate)
    return candidate


def _job_text(job: Job):
    return clip_resume_text(
        f"{job.title}\n\n{job.description}\n\n{job.requirements}",
        4000,
    )


def _joined(value):
    if isinstance(value, list):
        return ", ".join(
            clean_text(item) or ""
            for item in value
            if item is not None
        )
    return clean_text(value) or ""


def _save_score(db: Session, candidate: Candidate, job: Job, result: dict):
    existing = (
        db.query(CandidateScore)
        .filter(
            CandidateScore.candidate_id == candidate.id,
            CandidateScore.job_id == job.id,
        )
        .first()
    )
    if existing:
        return existing

    score = CandidateScore(
        candidate_id=candidate.id,
        job_id=job.id,
        score=float(result.get("score") or 0),
        reason=clean_text(result.get("reason")) or "",
        strengths=_joined(result.get("strengths")),
        weaknesses=_joined(result.get("weaknesses")),
    )
    db.add(score)
    return score


def create_candidate_and_score(
    db: Session,
    application: Application,
):
    text = clip_resume_text(extract_resume_text(application.attachment_path))
    job = application.job
    candidate = (
        db.query(Candidate)
        .filter(Candidate.application_id == application.id)
        .first()
    )

    if candidate is None:
        result = extract_candidate_profile_and_score(
            text,
            _job_text(job),
        )
        projects = "\n\n".join(
            f"{clean_text(project.get('name') or '')}: {clean_text(project.get('summary') or '')}"
            for project in result.get("projects", [])
            if isinstance(project, dict)
        )
        experience = "\n\n".join(
            f"{clean_text(item.get('company') or '')} ({clean_text(item.get('duration') or '')}): {clean_text(item.get('summary') or '')}"
            for item in result.get("experience", [])
            if isinstance(item, dict)
        )
        candidate = Candidate(
            application_id=application.id,
            name=clean_text(result.get("name")),
            email=clean_text(result.get("email")),
            phone=clean_text(result.get("phone")),
            skills=_joined(result.get("skills")),
            projects=projects,
            experience=experience,
            resume_text=clean_text(text),
        )
        db.add(candidate)
        db.flush()
        _save_score(db, candidate, job, result)
    else:
        from app.matching.evaluator import evaluate_candidate

        already_scored = (
            db.query(CandidateScore)
            .filter(
                CandidateScore.candidate_id == candidate.id,
                CandidateScore.job_id == job.id,
            )
            .first()
        )
        if already_scored is None:
            _save_score(
                db,
                candidate,
                job,
                evaluate_candidate(candidate.resume_text, _job_text(job)),
            )

    application.status = "PROCESSED"
    application.processing_started_at = None
    db.commit()
    db.refresh(candidate)
    return candidate


def request_resume_processing(
    db: Session,
    application_id: int,
):
    application = (
        db.query(Application)
        .filter(Application.id == application_id)
        .with_for_update()
        .first()
    )
    if not application:
        return None

    candidate = (
        db.query(Candidate)
        .filter(Candidate.application_id == application.id)
        .first()
    )
    if candidate:
        application.status = "PROCESSED"
        application.processing_started_at = None
        db.commit()
        return {
            "application_id": application.id,
            "candidate_id": candidate.id,
            "status": "PROCESSED",
        }

    if application.status != "PROCESSING":
        application.status = "PENDING"
        application.processing_started_at = None
        db.commit()

    return {
        "application_id": application.id,
        "candidate_id": None,
        "status": application.status,
    }


def process_resume_by_application(
    db: Session,
    application_id: int,
):
    return request_resume_processing(db, application_id)
