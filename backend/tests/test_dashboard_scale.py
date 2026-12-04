import os
import time
import unittest
from datetime import datetime, timedelta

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

from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.applications.models import Application
from app.candidates.models import Candidate
from app.core.database import Base
from app.dashboard.service import get_dashboard_data, get_dashboard_jobs
from app.jobs.models import Job
from app.matching.models import CandidateScore

APPLICATION_COUNT = 500


class DashboardScaleTests(unittest.TestCase):
    def setUp(self):
        self.engine = create_engine(
            "sqlite://",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )
        self.session_factory = sessionmaker(bind=self.engine, expire_on_commit=False)
        Base.metadata.create_all(self.engine)
        self.db = self.session_factory()
        self.job = Job(
            title="Scale role",
            description="Load test",
            requirements="None",
            status="OPEN",
        )
        self.db.add(self.job)
        self.db.commit()
        self.started = datetime(2026, 1, 1)
        self._seed()

    def tearDown(self):
        self.db.close()
        Base.metadata.drop_all(self.engine)
        self.engine.dispose()

    def _seed(self):
        pending = 0
        processing = 0
        failed = 0
        ranked = 0
        for index in range(APPLICATION_COUNT):
            if index < 20:
                status = "PENDING"
                pending += 1
            elif index < 25:
                status = "PROCESSING"
                processing += 1
            elif index < 55:
                status = "FAILED"
                failed += 1
            else:
                status = "PROCESSED"
                ranked += 1
            application = Application(
                job_id=self.job.id,
                sender_email=f"applicant{index}@example.test",
                subject=f"Application {index}",
                status=status,
                processing_attempts=0,
                message_id=f"scale-{index}",
                created_at=self.started + timedelta(seconds=index),
            )
            self.db.add(application)
            self.db.flush()
            if status == "PROCESSED":
                candidate = Candidate(
                    application_id=application.id,
                    name=f"Applicant {index}",
                    email=application.sender_email,
                    resume_text="short",
                    status="PROCESSED",
                )
                self.db.add(candidate)
                self.db.flush()
                self.db.add(
                    CandidateScore(
                        candidate_id=candidate.id,
                        job_id=self.job.id,
                        score=float(index % 100),
                        reason="fit",
                        strengths="clear",
                        weaknesses="thin",
                    )
                )
        self.db.commit()
        self.pending = pending
        self.processing = processing
        self.failed = failed
        self.ranked = ranked

    def _count_statements(self, fn):
        statements = []

        def before_cursor_execute(conn, cursor, statement, parameters, context, executemany):
            statements.append(statement)

        event.listen(self.engine, "before_cursor_execute", before_cursor_execute)
        started = time.perf_counter()
        try:
            result = fn()
        finally:
            elapsed = time.perf_counter() - started
            event.remove(self.engine, "before_cursor_execute", before_cursor_execute)
        return result, statements, elapsed

    def test_five_hundred_applications_stay_paged(self):
        stats, _, _ = self._count_statements(lambda: get_dashboard_data(self.db))
        self.assertEqual(stats["total_applications"], APPLICATION_COUNT)
        self.assertEqual(stats["pending_applications"], self.pending)
        self.assertEqual(stats["processed_applications"], self.ranked)
        self.assertEqual(stats["total_candidates"], self.ranked)
        self.assertEqual(stats["total_scores"], self.ranked)

        payload, statements, elapsed = self._count_statements(
            lambda: get_dashboard_jobs(self.db, focus_job_id=self.job.id)
        )
        self.assertEqual(len(payload), 1)
        job = payload[0]
        self.assertEqual(job["pipeline_total"], APPLICATION_COUNT)
        self.assertEqual(job["candidate_total"], self.ranked)
        self.assertEqual(job["active_applications"], self.pending + self.processing)
        self.assertLessEqual(len(job["pipeline"]), 50)
        self.assertEqual(len(job["candidates"]), 25)
        self.assertNotIn("resume_text", job["pipeline"][0])
        self.assertNotIn("resume_text", job["candidates"][0])
        scores = [row["score"] for row in job["candidates"]]
        self.assertEqual(scores, sorted(scores, reverse=True))
        failed_rows = [row for row in job["pipeline"] if row["pipeline_status"] == "Failed"]
        self.assertGreater(len(failed_rows), 0)
        self.assertLess(len(statements), 20)
        self.assertLess(elapsed, 2.0)
        print(
            f"500 applications: page {len(job['pipeline'])} pipeline / "
            f"{len(job['candidates'])} ranked, {len(statements)} queries, {elapsed:.3f}s"
        )

    def test_page_cap_and_second_page(self):
        first = get_dashboard_jobs(
            self.db,
            pipeline_limit=500,
            candidate_limit=500,
            focus_job_id=self.job.id,
        )[0]
        self.assertLessEqual(len(first["candidates"]), 100)
        self.assertLessEqual(len(first["pipeline"]), 125)
        second = get_dashboard_jobs(
            self.db,
            pipeline_limit=25,
            candidate_limit=25,
            pipeline_offset=25,
            candidate_offset=25,
            focus_job_id=self.job.id,
        )[0]
        first_ids = {row["application_id"] for row in first["pipeline"][:25]}
        second_ids = {row["application_id"] for row in second["pipeline"][:25]}
        self.assertTrue(first_ids.isdisjoint(second_ids))
        first_scores = [row["candidate_id"] for row in first["candidates"][:25]]
        second_scores = [row["candidate_id"] for row in second["candidates"]]
        self.assertTrue(set(first_scores).isdisjoint(second_scores))


if __name__ == "__main__":
    unittest.main()
