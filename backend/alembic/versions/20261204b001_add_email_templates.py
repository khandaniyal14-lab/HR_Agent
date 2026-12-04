"""add email templates

Revision ID: 20261204b001
Revises: 20261204a001
Create Date: 2026-12-04

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op


revision: str = "20261204b001"
down_revision: Union[str, Sequence[str], None] = "20261204a001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "email_templates",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("kind", sa.String(), nullable=False),
        sa.Column("subject", sa.String(), nullable=False),
        sa.Column("body", sa.Text(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("kind"),
    )
    op.create_index("ix_email_templates_id", "email_templates", ["id"])


def downgrade() -> None:
    op.drop_index("ix_email_templates_id", table_name="email_templates")
    op.drop_table("email_templates")
