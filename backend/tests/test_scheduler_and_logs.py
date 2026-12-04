import io
import logging
import os
import unittest
from unittest.mock import patch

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

from app.core.logging import StructuredLogFilter, configure_logging
from app.core import scheduler


class SchedulerLockTests(unittest.TestCase):
    def test_leader_check_reads_the_lock_without_releasing_it(self):
        statements = []

        class Result:
            def scalar(self):
                return True

        class Connection:
            def execute(self, statement, params=None):
                statements.append(str(statement))
                return Result()

            def commit(self):
                return None

        connection = Connection()
        with patch.object(scheduler, "_lock_connection", connection):
            self.assertTrue(scheduler._scheduler_lock_is_held())

        sql = "\n".join(statements)
        self.assertIn("pg_locks", sql)
        self.assertNotIn("pg_advisory_unlock", sql)
        self.assertNotIn("pg_try_advisory_lock", sql)


class StructuredLogTests(unittest.TestCase):
    def test_job_context_is_included_in_the_log_line(self):
        configure_logging()
        stream = io.StringIO()
        handler = logging.StreamHandler(stream)
        handler.addFilter(StructuredLogFilter())
        logger = logging.getLogger("app.tests.monitoring")
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
        try:
            logger.info(
                "Scheduled job finished",
                extra={
                    "job_name": "resume_processor",
                    "duration_seconds": 1.25,
                    "application_ids": [4, 9],
                },
            )
        finally:
            logger.removeHandler(handler)

        line = stream.getvalue()
        self.assertIn("resume_processor", line)
        self.assertIn("1.25", line)
        self.assertIn("[4, 9]", line)


if __name__ == "__main__":
    unittest.main()
