"""persist the auto-remediation switch

Revision ID: f2b7c1d90e44
Revises: e7c1a9d44b10
Create Date: 2026-12-21 14:30:00.000000

"""
import sqlalchemy as sa
from alembic import op


revision = "f2b7c1d90e44"
down_revision = "e7c1a9d44b10"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "app_settings",
        sa.Column("key", sa.String(length=80), nullable=False),
        sa.Column("value", sa.String(length=255), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("key"),
    )


def downgrade():
    op.drop_table("app_settings")
