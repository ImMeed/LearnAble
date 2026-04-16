"""bi-weekly questionnaires table

Revision ID: 20260416_0016
Revises: 20260416_0015
Create Date: 2026-04-16 10:30:00
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = "20260416_0016"
down_revision = "20260416_0015"
branch_labels = None
depends_on = None


QUESTIONNAIRE_STATUS = postgresql.ENUM(
    "draft",
    "submitted",
    name="bi_weekly_questionnaire_status",
    create_type=False,
)


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)

    QUESTIONNAIRE_STATUS.create(bind, checkfirst=True)

    if not inspector.has_table("bi_weekly_questionnaires"):
        op.create_table(
            "bi_weekly_questionnaires",
            sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
            sa.Column("teacher_id", postgresql.UUID(as_uuid=True), nullable=False),
            sa.Column("student_id", postgresql.UUID(as_uuid=True), nullable=False),
            sa.Column("psychologist_id", postgresql.UUID(as_uuid=True), nullable=True),
            sa.Column("period_start", sa.Date(), nullable=False),
            sa.Column("period_end", sa.Date(), nullable=False),
            sa.Column("responses", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
            sa.Column("status", QUESTIONNAIRE_STATUS, nullable=False, server_default="draft"),
            sa.Column("submitted_at", sa.DateTime(timezone=True), nullable=True),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
            sa.ForeignKeyConstraint(["teacher_id"], ["users.id"], ondelete="CASCADE"),
            sa.ForeignKeyConstraint(["student_id"], ["users.id"], ondelete="CASCADE"),
            sa.ForeignKeyConstraint(["psychologist_id"], ["users.id"], ondelete="SET NULL"),
            sa.PrimaryKeyConstraint("id"),
        )

    index_names = {index["name"] for index in inspector.get_indexes("bi_weekly_questionnaires")}
    if "ix_bi_weekly_questionnaires_teacher" not in index_names:
        op.create_index("ix_bi_weekly_questionnaires_teacher", "bi_weekly_questionnaires", ["teacher_id"])
    if "ix_bi_weekly_questionnaires_student" not in index_names:
        op.create_index("ix_bi_weekly_questionnaires_student", "bi_weekly_questionnaires", ["student_id"])
    if "ix_bi_weekly_questionnaires_psychologist" not in index_names:
        op.create_index("ix_bi_weekly_questionnaires_psychologist", "bi_weekly_questionnaires", ["psychologist_id"])
    if "ix_bi_weekly_questionnaires_status_created" not in index_names:
        op.create_index(
            "ix_bi_weekly_questionnaires_status_created",
            "bi_weekly_questionnaires",
            ["status", "created_at"],
        )


def downgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    if inspector.has_table("bi_weekly_questionnaires"):
        index_names = {index["name"] for index in inspector.get_indexes("bi_weekly_questionnaires")}
        if "ix_bi_weekly_questionnaires_status_created" in index_names:
            op.drop_index("ix_bi_weekly_questionnaires_status_created", table_name="bi_weekly_questionnaires")
        if "ix_bi_weekly_questionnaires_psychologist" in index_names:
            op.drop_index("ix_bi_weekly_questionnaires_psychologist", table_name="bi_weekly_questionnaires")
        if "ix_bi_weekly_questionnaires_student" in index_names:
            op.drop_index("ix_bi_weekly_questionnaires_student", table_name="bi_weekly_questionnaires")
        if "ix_bi_weekly_questionnaires_teacher" in index_names:
            op.drop_index("ix_bi_weekly_questionnaires_teacher", table_name="bi_weekly_questionnaires")
        op.drop_table("bi_weekly_questionnaires")
