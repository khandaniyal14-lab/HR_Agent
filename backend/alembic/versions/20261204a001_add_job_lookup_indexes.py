"""add job lookup indexes

Revision ID: 20261204a001
Revises: 20261203a001
Create Date: 2026-12-04

"""
from typing import Sequence, Union

from alembic import op


revision: str = "20261204a001"
down_revision: Union[str, Sequence[str], None] = "20261203a001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_index("ix_applications_job_id", "applications", ["job_id"])
    op.create_index("ix_candidate_scores_job_id", "candidate_scores", ["job_id"])


def downgrade() -> None:
    op.drop_index("ix_candidate_scores_job_id", table_name="candidate_scores")
    op.drop_index("ix_applications_job_id", table_name="applications")
