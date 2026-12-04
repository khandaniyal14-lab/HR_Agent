"""add worker claims and acknowledgment outbox index

Revision ID: 20261202a001
Revises: 3960ede66255
Create Date: 2026-12-02

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "20261202a001"
down_revision: Union[str, Sequence[str], None] = "3960ede66255"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "applications",
        sa.Column("processing_started_at", sa.DateTime(), nullable=True),
    )
    op.create_index(
        "ix_applications_processing_queue",
        "applications",
        ["status", "processing_started_at", "created_at"],
        unique=False,
    )
    op.create_index(
        "ix_candidate_scores_candidate_job",
        "candidate_scores",
        ["candidate_id", "job_id"],
        unique=False,
    )

    op.execute(
        """
        WITH ranked AS (
            SELECT
                id,
                ROW_NUMBER() OVER (
                    PARTITION BY candidate_id
                    ORDER BY
                        CASE WHEN status = 'SENT' THEN 0 ELSE 1 END,
                        created_at ASC NULLS LAST,
                        id ASC
                ) AS position
            FROM candidate_communications
            WHERE type = 'APPLICATION_RECEIVED'
        )
        UPDATE candidate_communications AS communication
        SET status = 'DUPLICATE'
        FROM ranked
        WHERE communication.id = ranked.id
          AND ranked.position > 1
        """
    )
    op.create_index(
        "uq_candidate_application_received",
        "candidate_communications",
        ["candidate_id"],
        unique=True,
        postgresql_where=sa.text(
            "type = 'APPLICATION_RECEIVED' "
            "AND (status IS NULL OR status <> 'DUPLICATE')"
        ),
    )


def downgrade() -> None:
    op.drop_index(
        "uq_candidate_application_received",
        table_name="candidate_communications",
    )
    op.execute(
        """
        UPDATE candidate_communications
        SET status = 'SENT'
        WHERE type = 'APPLICATION_RECEIVED'
          AND status = 'DUPLICATE'
        """
    )
    op.drop_index(
        "ix_candidate_scores_candidate_job",
        table_name="candidate_scores",
    )
    op.drop_index(
        "ix_applications_processing_queue",
        table_name="applications",
    )
    op.drop_column("applications", "processing_started_at")
