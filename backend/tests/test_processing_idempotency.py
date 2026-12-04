import os
import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import Mock, patch

os.environ.update(
    {
        "APP_NAME": "test",
        "ENVIRONMENT": "test",
        "secret_key": "test",
        "client_id": "test",
        "client_secret": "test",
        "DATABASE_URL": "sqlite://",
        "JWT_SECRET_KEY": "test",
        "JWT_ALGORITHM": "HS256",
        "JWT_ACCESS_TOKEN_EXPIRE_MINUTES": "30",
    }
)

from sqlalchemy import create_engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.applications.models import Application
from app.applications.service import retry_failed_application
from app.candidates.service import (
    delete_candidate_record,
    delete_people_for_job,
    list_people_for_job,
)
from app.candidates.models import Candidate
from app.communication.models import CandidateCommunication
from app.jobs.models import Job
from app.cleanup.service import delete_job_data
from app.communication.service import send_rejection_email
from app.jobs.service import close_job, save_manual_resume
from app.matching.models import CandidateScore
from app.core.database import Base
from app.communication import gmail_sender
from app.email import gmail_service, listener
from app.matching import worker as matching_worker
from app.resumes import worker as resume_worker


class ProcessingIdempotencyTests(unittest.TestCase):
    def setUp(self):
        self.engine = create_engine(
            "sqlite://",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )
        self.session_factory = sessionmaker(
            bind=self.engine,
            expire_on_commit=False,
        )
        Base.metadata.create_all(self.engine)
        self.db = self.session_factory()
        self.job = Job(
            title="Engineer",
            description="Build software",
            requirements="Python",
            status="OPEN",
        )
        self.db.add(self.job)
        self.db.commit()

    def tearDown(self):
        self.db.close()
        Base.metadata.drop_all(self.engine)
        self.engine.dispose()

    def test_repeated_gmail_message_creates_one_application_only(self):
        message = {"id": "gmail-message-1"}
        email = {"payload": {"headers": []}}

        with (
            patch.object(
                listener,
                "get_unread_emails",
                return_value=[message, message],
            ),
            patch.object(listener, "get_email_details", return_value=email),
            patch.object(
                listener,
                "extract_email_headers",
                return_value={
                    "sender": "candidate@example.test",
                    "subject": "Engineer application",
                },
            ),
            patch.object(listener, "extract_body", return_value="Applying"),
            patch.object(
                listener,
                "extract_attachments",
                return_value=[{"filename": "resume.pdf", "data": b"pdf"}],
            ),
            patch.object(
                listener,
                "save_resume_file",
                return_value="uploads/1_resume.pdf",
            ),
            patch.object(listener, "mark_as_read"),
        ):
            listener.process_unread_emails(object(), self.db)

        self.assertEqual(self.db.query(Application).count(), 1)
        self.assertEqual(self.db.query(Candidate).count(), 0)
        self.assertEqual(
            self.db.query(Application).one().message_id,
            "gmail-message-1",
        )

    def test_unmatched_subject_stays_unread_and_creates_no_application(self):
        service = object()
        with (
            patch.object(
                listener,
                "get_unread_emails",
                return_value=[{"id": "gmail-message-other-job"}],
            ),
            patch.object(listener, "get_email_details", return_value={"payload": {}}),
            patch.object(
                listener,
                "extract_email_headers",
                return_value={
                    "sender": "candidate@example.test",
                    "subject": "Designer application",
                },
            ),
            patch.object(listener, "mark_as_read") as mark_read,
            patch.object(listener, "mark_as_unread") as mark_unread,
        ):
            listener.process_unread_emails(service, self.db)

        self.assertEqual(self.db.query(Application).count(), 0)
        mark_read.assert_not_called()
        mark_unread.assert_called_once_with(service, "gmail-message-other-job")

    def test_application_message_id_constraint_prevents_duplicate_rows(self):
        application = Application(
            job_id=self.job.id,
            sender_email="candidate@example.test",
            subject="Engineer application",
            message_id="gmail-message-unique",
        )
        self.db.add(application)
        self.db.commit()

        self.db.add(
            Application(
                job_id=self.job.id,
                sender_email="candidate@example.test",
                subject="Duplicate application",
                message_id="gmail-message-unique",
            )
        )
        with self.assertRaises(IntegrityError):
            self.db.commit()
        self.db.rollback()
        self.assertEqual(self.db.query(Application).count(), 1)

    def test_candidate_application_constraint_prevents_duplicate_candidates(self):
        application = Application(
            job_id=self.job.id,
            sender_email="candidate@example.test",
            subject="Engineer application",
            attachment_path="resume.pdf",
            message_id="gmail-message-unique-candidate",
            status="PROCESSED",
        )
        self.db.add(application)
        self.db.commit()

        self.db.add(
            Candidate(
                application_id=application.id,
                name="Candidate",
                resume_text="resume",
            )
        )
        self.db.commit()
        self.db.add(
            Candidate(
                application_id=application.id,
                name="Duplicate",
                resume_text="resume",
            )
        )
        with self.assertRaises(IntegrityError):
            self.db.commit()
        self.db.rollback()
        self.assertEqual(self.db.query(Candidate).count(), 1)

    def test_second_processing_failure_does_not_block_the_queue(self):
        application = Application(
            job_id=self.job.id,
            sender_email="candidate@example.test",
            subject="Engineer application",
            attachment_path="resume.pdf",
            message_id="gmail-message-fail-twice",
            status="PROCESSING",
            processing_attempts=0,
        )
        self.db.add(application)
        self.db.commit()

        resume_worker._reset_application_for_retry(self.db, application.id)
        self.db.expire_all()
        retried = self.db.get(Application, application.id)
        self.assertEqual(retried.status, "PENDING")
        self.assertEqual(retried.processing_attempts, 1)

        retried.status = "PROCESSING"
        self.db.commit()
        resume_worker._reset_application_for_retry(self.db, application.id)
        self.db.expire_all()
        failed = self.db.get(Application, application.id)
        self.assertEqual(failed.status, "FAILED")
        self.assertEqual(failed.processing_attempts, 2)
        self.assertEqual(
            resume_worker._claim_pending_applications(self.db, batch_size=1),
            [],
        )

    def test_stale_processing_claim_is_recovered(self):
        stale = Application(
            job_id=self.job.id,
            sender_email="stale@example.test",
            subject="Engineer application",
            attachment_path="stale.pdf",
            message_id="gmail-message-stale",
            status="PROCESSING",
            processing_started_at=(
                datetime.now(timezone.utc).replace(tzinfo=None)
                - timedelta(minutes=20)
            ),
        )
        fresh = Application(
            job_id=self.job.id,
            sender_email="fresh@example.test",
            subject="Engineer application",
            attachment_path="fresh.pdf",
            message_id="gmail-message-fresh",
            status="PROCESSING",
            processing_started_at=datetime.now(timezone.utc).replace(tzinfo=None),
        )
        self.db.add_all([stale, fresh])
        self.db.commit()

        claimed_ids = resume_worker._claim_pending_applications(
            self.db,
            batch_size=1,
        )

        self.assertEqual(claimed_ids, [stale.id])
        self.db.expire_all()
        self.assertEqual(self.db.get(Application, fresh.id).status, "PROCESSING")
        self.assertGreater(
            self.db.get(Application, stale.id).processing_started_at,
            datetime.now(timezone.utc).replace(tzinfo=None)
            - timedelta(minutes=1),
        )

    def test_acknowledgment_outbox_constraint_prevents_duplicate_rows(self):
        application = Application(
            job_id=self.job.id,
            sender_email="candidate@example.test",
            subject="Engineer application",
            attachment_path="resume.pdf",
            message_id="gmail-message-unique-ack",
            status="PROCESSED",
        )
        self.db.add(application)
        self.db.commit()
        candidate = Candidate(
            application_id=application.id,
            name="Candidate",
            resume_text="resume",
        )
        self.db.add(candidate)
        self.db.commit()

        self.db.add(
            CandidateCommunication(
                candidate_id=candidate.id,
                type="APPLICATION_RECEIVED",
                subject="Received",
                body="Thanks",
                status="SENT",
            )
        )
        self.db.commit()
        self.db.add(
            CandidateCommunication(
                candidate_id=candidate.id,
                type="APPLICATION_RECEIVED",
                subject="Duplicate",
                body="Thanks again",
                status="PENDING",
            )
        )
        with self.assertRaises(IntegrityError):
            self.db.commit()
        self.db.rollback()
        self.assertEqual(self.db.query(CandidateCommunication).count(), 1)

    def test_matching_query_returns_only_unscored_candidate_job_pairs(self):
        applications = [
            Application(
                job_id=self.job.id,
                sender_email=f"candidate-{index}@example.test",
                subject="Engineer application",
                attachment_path=f"resume-{index}.pdf",
                message_id=f"gmail-message-{index}",
                status="PROCESSED",
            )
            for index in range(2)
        ]
        self.db.add_all(applications)
        self.db.commit()

        candidates = [
            Candidate(
                application_id=application.id,
                name=f"Candidate {index}",
                resume_text="resume",
            )
            for index, application in enumerate(applications)
        ]
        self.db.add_all(candidates)
        self.db.commit()
        self.db.add(
            CandidateScore(
                candidate_id=candidates[0].id,
                job_id=self.job.id,
                score=80,
            )
        )
        self.db.commit()

        candidate, job = matching_worker._next_unscored_candidate(self.db)
        self.assertEqual(candidate.id, candidates[1].id)
        self.assertEqual(job.id, self.job.id)

    def test_gmail_transient_failure_retries_with_bounded_attempts(self):
        request = Mock()
        request.execute.side_effect = [
            ConnectionError("temporary network failure"),
            {"messages": []},
        ]

        with patch("app.email.gmail_service.time.sleep"):
            result = gmail_service.execute_gmail_request(
                request,
                "test_operation",
            )

        self.assertEqual(result, {"messages": []})
        self.assertEqual(request.execute.call_count, 2)

    def test_ack_send_reconciles_accepted_message_before_retrying(self):
        class FakeRequest:
            def __init__(self, callback):
                self.callback = callback

            def execute(self, num_retries=0):
                return self.callback()

        class FakeMessages:
            def __init__(self):
                self.sent = False
                self.send_count = 0

            def list(self, **kwargs):
                return FakeRequest(
                    lambda: {
                        "messages": [{"id": "gmail-ack-1"}] if self.sent else []
                    }
                )

            def send(self, **kwargs):
                def send_once():
                    self.send_count += 1
                    self.sent = True
                    raise ConnectionError("response lost after Gmail accepted send")

                return FakeRequest(send_once)

        class FakeService:
            def __init__(self):
                self.message_api = FakeMessages()

            def users(self):
                return self

            def messages(self):
                return self.message_api

        service = FakeService()
        with (
            patch(
                "app.communication.gmail_sender.load_gmail_service",
                return_value=service,
            ),
            patch("app.communication.gmail_sender.time.sleep"),
        ):
            result = gmail_sender.send_email(
                self.db,
                "candidate@example.test",
                "Application received",
                "Thank you",
                rfc_message_id="<application-received-42@smart-hr.local>",
            )

        self.assertEqual(result["id"], "gmail-ack-1")
        self.assertEqual(service.message_api.send_count, 1)

    def test_ollama_and_gmail_failures_recover_without_duplicate_candidate_or_ack(self):
        application = Application(
            job_id=self.job.id,
            sender_email="candidate@example.test",
            subject="Engineer application",
            body="Applying",
            attachment_path="resume.pdf",
            message_id="gmail-message-2",
            status="PENDING",
        )
        self.db.add(application)
        self.db.commit()
        application_id = application.id

        details = {
            "name": "Candidate",
            "email": "candidate@example.test",
            "phone": "",
            "skills": ["Python"],
            "projects": [],
            "experience": [],
        }

        with (
            patch.object(
                resume_worker,
                "SessionLocal",
                self.session_factory,
            ),
            patch(
                "app.resumes.service.extract_resume_text",
                return_value="resume text",
            ),
            patch(
                "app.resumes.service.extract_candidate_details",
                side_effect=[ConnectionError("Ollama unavailable"), details],
            ) as parse_resume,
            patch(
                "app.communication.service.send_email",
                side_effect=[
                    ConnectionError("Gmail unavailable before send"),
                    {"id": "gmail-sent-message"},
                ],
            ) as send_message,
        ):
            resume_worker.process_pending_resumes()

            self.db.expire_all()
            failed_application = self.db.get(Application, application_id)
            self.assertEqual(failed_application.status, "PENDING")
            self.assertIsNone(failed_application.processing_started_at)
            self.assertEqual(self.db.query(Candidate).count(), 0)

            resume_worker.process_pending_resumes()

            self.db.expire_all()
            processed_application = self.db.get(Application, application_id)
            self.assertEqual(processed_application.status, "PROCESSED")
            self.assertEqual(self.db.query(Candidate).count(), 1)
            self.assertEqual(
                self.db.query(CandidateCommunication).one().status,
                "PENDING",
            )

            resume_worker.process_pending_resumes()
            resume_worker.process_pending_resumes()

        self.assertEqual(self.db.query(Candidate).count(), 1)
        self.assertEqual(
            self.db.query(CandidateCommunication).filter(
                CandidateCommunication.type == "APPLICATION_RECEIVED"
            ).count(),
            1,
        )
        self.assertEqual(
            self.db.query(CandidateCommunication).one().status,
            "SENT",
        )
        self.assertEqual(parse_resume.call_count, 2)
        self.assertEqual(send_message.call_count, 2)

    def test_people_page_keeps_interview_and_hired_and_can_delete_them(self):
        ranked_application = Application(
            job_id=self.job.id,
            sender_email="ranked@example.test",
            subject="Engineer application",
            message_id="people-ranked",
            status="PROCESSED",
        )
        invited_application = Application(
            job_id=self.job.id,
            sender_email="invited@example.test",
            subject="Engineer application",
            message_id="people-invited",
            status="PROCESSED",
        )
        hired_application = Application(
            job_id=self.job.id,
            sender_email="hired@example.test",
            subject="Engineer application",
            message_id="people-hired",
            status="PROCESSED",
        )
        self.db.add_all([ranked_application, invited_application, hired_application])
        self.db.commit()
        ranked = Candidate(
            application_id=ranked_application.id,
            name="Ranked Person",
            email="ranked@example.test",
            resume_text="resume",
        )
        invited = Candidate(
            application_id=invited_application.id,
            name="Invited Person",
            email="invited@example.test",
            phone="555",
            resume_text="resume",
        )
        hired = Candidate(
            application_id=hired_application.id,
            name="Hired Person",
            email="hired@example.test",
            resume_text="resume",
            status="HIRED",
        )
        self.db.add_all([ranked, invited, hired])
        self.db.commit()
        self.db.add(
            CandidateCommunication(
                candidate_id=invited.id,
                type="INTERVIEW_INVITATION",
                subject="Interview",
                body="Date:\n2026-12-10\n\nTime:\n10:00\n",
                status="SENT",
            )
        )
        self.db.commit()

        people = list_people_for_job(self.db, self.job.id)["people"]
        stages = {person["name"]: person["stage"] for person in people}
        self.assertEqual(stages, {
            "Invited Person": "Interview",
            "Hired Person": "Hired",
        })
        invited_profile = next(person for person in people if person["name"] == "Invited Person")
        self.assertEqual(invited_profile["interview_date"], "2026-12-10")
        self.assertEqual(invited_profile["interview_time"], "10:00")

        delete_candidate_record(self.db, invited.id)
        self.db.expire_all()
        self.assertIsNone(self.db.get(Candidate, invited.id))
        self.assertIsNone(self.db.get(Application, invited_application.id))
        self.assertIsNotNone(self.db.get(Candidate, ranked.id))

        result = delete_people_for_job(self.db, self.job.id)
        self.db.expire_all()
        self.assertEqual(result["deleted"], 1)
        self.assertIsNone(self.db.get(Candidate, hired.id))
        self.assertIsNotNone(self.db.get(Candidate, ranked.id))
        self.assertEqual(list_people_for_job(self.db, self.job.id)["people"], [])

    def test_retry_returns_a_failed_application_to_the_queue(self):
        application = Application(
            job_id=self.job.id,
            sender_email="candidate@example.test",
            subject="Engineer application",
            attachment_path="resume.pdf",
            message_id="gmail-message-failed-retry",
            status="FAILED",
            processing_attempts=2,
        )
        self.db.add(application)
        self.db.commit()

        result = retry_failed_application(self.db, application.id)
        self.db.expire_all()
        retried = self.db.get(Application, application.id)
        self.assertEqual(result["status"], "PENDING")
        self.assertEqual(retried.status, "PENDING")
        self.assertEqual(retried.processing_attempts, 0)
        self.assertIsNone(retried.processing_started_at)

    def test_manual_resume_is_queued_and_other_files_are_refused(self):
        from fastapi import HTTPException

        result = save_manual_resume(self.db, self.job.id, "candidate.pdf", b"%PDF-1.4")
        application = self.db.get(Application, result["application_id"])
        self.assertEqual(application.status, "PENDING")
        self.assertEqual(application.subject, "candidate.pdf")
        self.assertEqual(application.sender_email, "Uploaded manually")
        self.assertTrue(os.path.exists(application.attachment_path))
        os.remove(application.attachment_path)

        with self.assertRaises(HTTPException):
            save_manual_resume(self.db, self.job.id, "notes.txt", b"hello")
        self.assertEqual(
            self.db.query(Application).filter(Application.subject == "notes.txt").count(),
            0,
        )

    def test_rejection_email_is_sent_once_when_the_job_is_closed_again(self):
        application = Application(
            job_id=self.job.id,
            sender_email="candidate@example.test",
            subject="Engineer application",
            status="PROCESSED",
        )
        self.db.add(application)
        self.db.commit()
        candidate = Candidate(
            application_id=application.id,
            name="Candidate",
            email="candidate@example.test",
            resume_text="Python experience",
            status="PENDING",
        )
        self.db.add(candidate)
        self.db.commit()

        with patch(
            "app.communication.service.send_email",
            return_value={"id": "rejection-1"},
        ) as send_message:
            close_job(self.db, self.job.id)
            self.job.status = "OPEN"
            self.db.commit()
            close_job(self.db, self.job.id)

        self.assertEqual(send_message.call_count, 1)
        self.assertEqual(
            self.db.query(CandidateCommunication)
            .filter(CandidateCommunication.type == "REJECTION")
            .count(),
            1,
        )
        self.assertFalse(send_rejection_email(self.db, candidate))
        self.db.refresh(candidate)
        self.assertEqual(candidate.status, "REJECTED")

    def test_job_delete_removes_records_after_the_database_commit(self):
        result = save_manual_resume(self.db, self.job.id, "candidate.pdf", b"%PDF-1.4")
        application = self.db.get(Application, result["application_id"])
        stored_path = application.attachment_path
        self.assertTrue(os.path.exists(stored_path))

        delete_job_data(self.db, self.job.id)

        self.assertIsNone(self.db.get(Job, self.job.id))
        self.assertIsNone(self.db.get(Application, result["application_id"]))
        self.assertFalse(os.path.exists(stored_path))

    def test_job_delete_waits_while_a_resume_is_being_scored(self):
        from fastapi import HTTPException

        application = Application(
            job_id=self.job.id,
            sender_email="candidate@example.test",
            subject="Engineer application",
            attachment_path="uploads/not-removed.pdf",
            status="PROCESSING",
            processing_started_at=datetime.now(timezone.utc).replace(tzinfo=None),
        )
        self.db.add(application)
        self.db.commit()

        with self.assertRaises(HTTPException) as caught:
            delete_job_data(self.db, self.job.id)

        self.assertEqual(caught.exception.status_code, 409)
        self.assertIsNotNone(self.db.get(Job, self.job.id))
        self.assertIsNotNone(self.db.get(Application, application.id))


if __name__ == "__main__":
    unittest.main()
