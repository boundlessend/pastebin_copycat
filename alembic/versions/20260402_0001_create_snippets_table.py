"""create snippets table

Revision ID: 20260402_0001
Revises:
Create Date: 2026-04-02 00:00:00.000000
"""

from alembic import op
import sqlalchemy as sa


revision = "20260402_0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "snippets",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=True),
        sa.Column("language", sa.String(length=50), nullable=True),
        sa.Column(
            "is_public",
            sa.Boolean(),
            nullable=False,
            server_default=sa.false(),
        ),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_snippets_expires_at"),
        "snippets",
        ["expires_at"],
        unique=False,
    )
    op.create_index(
        op.f("ix_snippets_is_public"), "snippets", ["is_public"], unique=False
    )
    op.create_index(
        op.f("ix_snippets_language"), "snippets", ["language"], unique=False
    )


def downgrade() -> None:
    op.drop_index(op.f("ix_snippets_language"), table_name="snippets")
    op.drop_index(op.f("ix_snippets_is_public"), table_name="snippets")
    op.drop_index(op.f("ix_snippets_expires_at"), table_name="snippets")
    op.drop_table("snippets")
