import os
import unittest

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
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.matching.models import CandidateScore
from app.communication.service import list_email_templates, save_email_template
from app.communication.templates import render_template
from app.core.database import Base


class EmailTemplateTests(unittest.TestCase):
    def setUp(self):
        self.engine = create_engine(
            "sqlite://",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )
        Base.metadata.create_all(self.engine)
        self.db = sessionmaker(bind=self.engine)()

    def tearDown(self):
        self.db.close()
        Base.metadata.drop_all(self.engine)
        self.engine.dispose()

    def test_defaults_render_and_saved_copy_replaces_them(self):
        listed = {row["kind"]: row for row in list_email_templates(self.db)}
        self.assertIn("{candidate_name}", listed["REGISTRATION"]["body"])
        self.assertIn("{interview_date}", listed["SCHEDULE"]["body"])
        subject, body = render_template(
            listed["SCHEDULE"]["subject"],
            listed["SCHEDULE"]["body"],
            {
                "candidate_name": "Amina",
                "job_title": "Engineer",
                "interview_date": "2026-12-10",
                "interview_time": "10:00",
            },
        )
        self.assertEqual(subject, "Interview Invitation - Engineer")
        self.assertIn("Hello Amina", body)
        self.assertIn("2026-12-10", body)

        saved = save_email_template(
            self.db,
            "registration",
            "Welcome {candidate_name}",
            "Your profile for {job_title} is in.",
        )
        self.assertEqual(saved["kind"], "REGISTRATION")
        updated = {row["kind"]: row for row in list_email_templates(self.db)}
        self.assertEqual(updated["REGISTRATION"]["subject"], "Welcome {candidate_name}")
        self.assertIn("{job_title}", updated["SCHEDULE"]["subject"])


if __name__ == "__main__":
    unittest.main()
