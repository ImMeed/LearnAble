"""reconcile schema drift after merge

Revision ID: 20260416_0013
Revises: 20260416_0012
Create Date: 2026-04-16 12:05:00
"""

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "20260416_0013"
down_revision = "20260416_0012"
branch_labels = None
depends_on = None


def _table_names(inspector: sa.Inspector) -> set[str]:
    return set(inspector.get_table_names())


def _has_index(inspector: sa.Inspector, table_name: str, index_name: str) -> bool:
    return any(index.get("name") == index_name for index in inspector.get_indexes(table_name))


def _has_column(inspector: sa.Inspector, table_name: str, column_name: str) -> bool:
    return any(column.get("name") == column_name for column in inspector.get_columns(table_name))


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    table_names = _table_names(inspector)

    stale_security_tables: list[tuple[str, str | None]] = [
        ("role_change_log", "ix_role_change_log_target_user_id"),
        ("login_attempts", "ix_login_attempts_user_id"),
        ("used_totp_codes", "ix_used_totp_codes_user_id"),
        ("totp_secrets", None),
    ]

    for table_name, index_name in stale_security_tables:
        if table_name not in table_names:
            continue
        if index_name and _has_index(inspector, table_name, index_name):
            op.drop_index(index_name, table_name=table_name)
        op.drop_table(table_name)
        inspector = sa.inspect(bind)
        table_names = _table_names(inspector)

    stale_indexes = [
        ("classroom_courses", "ix_classroom_courses_classroom_id"),
        ("classroom_courses", "ix_classroom_courses_course_id"),
        ("classroom_enrollments", "ix_classroom_enrollments_classroom_id"),
        ("classroom_enrollments", "ix_classroom_enrollments_student_id"),
        ("student_course_completions", "ix_student_course_completions_lesson_id"),
        ("student_course_completions", "ix_student_course_completions_student_user_id"),
    ]

    for table_name, index_name in stale_indexes:
        if table_name in table_names and _has_index(inspector, table_name, index_name):
            op.drop_index(index_name, table_name=table_name)

    if "users" in table_names:
        if _has_column(inspector, "users", "totp_enabled"):
            op.drop_column("users", "totp_enabled")
        if _has_column(inspector, "users", "locked_until"):
            op.drop_column("users", "locked_until")


def downgrade() -> None:
    # This migration removes drift-only schema objects that are intentionally
    # absent from the canonical migration chain. Recreating them on downgrade
    # would reintroduce inconsistent schema state.
    pass
