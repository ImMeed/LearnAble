"""messages core tables and assistance thread linkage

Revision ID: 20260416_0015
Revises: 20260416_0014
Create Date: 2026-04-16 12:00:00
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = "20260416_0015"
down_revision = "20260416_0014"
branch_labels = None
depends_on = None


message_thread_type = postgresql.ENUM(
    "help_request",
    "direct",
    name="message_thread_type",
    create_type=False,
)

message_type = postgresql.ENUM(
    "help_request",
    "direct",
    "reply",
    name="message_type",
    create_type=False,
)


def upgrade() -> None:
    message_thread_type.create(op.get_bind(), checkfirst=True)
    message_type.create(op.get_bind(), checkfirst=True)

    op.create_table(
        "message_threads",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("subject", sa.String(length=255), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("participant_a_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("participant_b_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("thread_type", message_thread_type, nullable=False),
        sa.ForeignKeyConstraint(["participant_a_id"], ["users.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["participant_b_id"], ["users.id"], ondelete="CASCADE"),
    )
    op.create_index("ix_message_threads_participant_a", "message_threads", ["participant_a_id"])
    op.create_index("ix_message_threads_participant_b", "message_threads", ["participant_b_id"])
    op.create_index("ix_message_threads_thread_type", "message_threads", ["thread_type"])
    op.create_index(
        "ix_message_threads_direct_pair_unique",
        "message_threads",
        ["participant_a_id", "participant_b_id"],
        unique=True,
        postgresql_where=sa.text("thread_type = 'direct'"),
    )

    op.create_table(
        "messages",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("sender_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("recipient_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("thread_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("body", sa.Text(), nullable=False),
        sa.Column("is_read", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("message_type", message_type, nullable=False),
        sa.ForeignKeyConstraint(["sender_id"], ["users.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["recipient_id"], ["users.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["thread_id"], ["message_threads.id"], ondelete="SET NULL"),
    )
    op.create_index("ix_messages_thread_id", "messages", ["thread_id"])
    op.create_index("ix_messages_created_at", "messages", ["created_at"])
    op.create_index("ix_messages_recipient_unread", "messages", ["recipient_id", "is_read"])

    op.add_column("teacher_assistance_requests", sa.Column("thread_id", postgresql.UUID(as_uuid=True), nullable=True))
    op.create_foreign_key(
        "fk_teacher_assistance_requests_thread_id",
        "teacher_assistance_requests",
        "message_threads",
        ["thread_id"],
        ["id"],
        ondelete="SET NULL",
    )
    op.create_index("ix_teacher_assistance_requests_thread", "teacher_assistance_requests", ["thread_id"])


def downgrade() -> None:
    op.drop_index("ix_teacher_assistance_requests_thread", table_name="teacher_assistance_requests")
    op.drop_constraint("fk_teacher_assistance_requests_thread_id", "teacher_assistance_requests", type_="foreignkey")
    op.drop_column("teacher_assistance_requests", "thread_id")

    op.drop_index("ix_messages_recipient_unread", table_name="messages")
    op.drop_index("ix_messages_created_at", table_name="messages")
    op.drop_index("ix_messages_thread_id", table_name="messages")
    op.drop_table("messages")

    op.drop_index("ix_message_threads_direct_pair_unique", table_name="message_threads")
    op.drop_index("ix_message_threads_thread_type", table_name="message_threads")
    op.drop_index("ix_message_threads_participant_b", table_name="message_threads")
    op.drop_index("ix_message_threads_participant_a", table_name="message_threads")
    op.drop_table("message_threads")

    message_type.drop(op.get_bind(), checkfirst=True)
    message_thread_type.drop(op.get_bind(), checkfirst=True)
