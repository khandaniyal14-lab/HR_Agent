from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.applications.models import Application
from app.communication.models import CandidateCommunication
from app.jobs.models import Job
from app.matching.models import CandidateScore

from app.shared.file_storage import delete_resume_file

from . import repository
from .models import Candidate


def create_candidate(
    db: Session,
    data
):

    candidate = Candidate(

        application_id=data.application_id,

        name=data.name,

        email=data.email,

        phone=data.phone,

        resume_text=data.resume_text

    )

    return repository.create_candidate(
        db,
        candidate
    )


def get_candidates(
    db: Session
):

    return repository.get_candidates(db)


def get_candidate(
    db: Session,
    candidate_id: int
):

    return repository.get_candidate(
        db,
        candidate_id
    )



def hire_candidate(
    db,
    candidate_id: int
):

    candidate = (
        db.query(Candidate)
        .filter(
            Candidate.id == candidate_id
        )
        .first()
    )

    if not candidate:
        raise Exception(
            "Candidate not found"
        )


    candidate.status = "HIRED"


    db.commit()


    return {
        "message": "Candidate hired successfully"
    }


def _interview_details(body):
    interview_date = None
    interview_time = None
    if not body:
        return interview_date, interview_time

    lines = body.splitlines()
    for index, line in enumerate(lines):
        label = line.strip()
        if index + 1 >= len(lines):
            continue
        value = lines[index + 1].strip()
        if label == "Date:":
            interview_date = value or None
        elif label == "Time:":
            interview_time = value or None
    return interview_date, interview_time


def _latest_interview(db: Session, candidate_id: int):
    return (
        db.query(CandidateCommunication)
        .filter(
            CandidateCommunication.candidate_id == candidate_id,
            CandidateCommunication.type == "INTERVIEW_INVITATION",
        )
        .order_by(
            CandidateCommunication.sent_at.desc(),
            CandidateCommunication.id.desc(),
        )
        .first()
    )


def _people_profile(db: Session, candidate: Candidate, job: Job):
    invitation = _latest_interview(db, candidate.id)
    hired = (candidate.status or "").upper() == "HIRED"
    if invitation is None and not hired:
        return None

    interview_date, interview_time = _interview_details(
        invitation.body if invitation else None
    )
    return {
        "candidate_id": candidate.id,
        "name": candidate.name,
        "email": candidate.email,
        "phone": candidate.phone,
        "job_id": job.id,
        "job_title": job.title,
        "stage": "Hired" if hired else "Interview",
        "interview_date": interview_date,
        "interview_time": interview_time,
    }


def list_people_for_job(db: Session, job_id: int):
    job = db.query(Job).filter(Job.id == job_id).first()
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")

    candidates = (
        db.query(Candidate)
        .join(Application, Candidate.application_id == Application.id)
        .filter(Application.job_id == job.id)
        .order_by(Candidate.name, Candidate.id)
        .all()
    )
    people = []
    for candidate in candidates:
        profile = _people_profile(db, candidate, job)
        if profile is not None:
            people.append(profile)
    return {
        "job_id": job.id,
        "job_title": job.title,
        "people": people,
    }


def _delete_candidate_bundle(db: Session, candidate: Candidate):
    application = (
        db.query(Application)
        .filter(Application.id == candidate.application_id)
        .first()
    )
    if application and application.attachment_path:
        delete_resume_file(application.attachment_path)

    db.query(CandidateScore).filter(
        CandidateScore.candidate_id == candidate.id
    ).delete(synchronize_session=False)
    db.query(CandidateCommunication).filter(
        CandidateCommunication.candidate_id == candidate.id
    ).delete(synchronize_session=False)
    db.delete(candidate)
    if application is not None:
        db.delete(application)


def delete_candidate_record(db: Session, candidate_id: int):
    candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
    if candidate is None:
        raise HTTPException(status_code=404, detail="Candidate not found")

    _delete_candidate_bundle(db, candidate)
    db.commit()
    return {"message": "Candidate record deleted"}


def delete_people_for_job(db: Session, job_id: int):
    people = list_people_for_job(db, job_id)
    deleted = 0
    for profile in people["people"]:
        candidate = db.query(Candidate).filter(Candidate.id == profile["candidate_id"]).first()
        if candidate is None:
            continue
        _delete_candidate_bundle(db, candidate)
        deleted += 1
    db.commit()
    return {
        "message": "Interview and hired records deleted",
        "deleted": deleted,
    }