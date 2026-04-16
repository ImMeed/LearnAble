"""normalize bi-weekly questionnaire enum label casing

Revision ID: 20260416_0017
Revises: 20260416_0016
Create Date: 2026-04-16 19:05:00
"""

from alembic import op

# revision identifiers, used by Alembic.
revision = "20260416_0017"
down_revision = "20260416_0016"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        """
        DO $$
        DECLARE
            has_upper_submitted boolean;
            has_lower_submitted boolean;
            has_upper_draft boolean;
            has_lower_draft boolean;
        BEGIN
            SELECT EXISTS (
                SELECT 1
                FROM pg_type t
                JOIN pg_enum e ON e.enumtypid = t.oid
                WHERE t.typname = 'bi_weekly_questionnaire_status'
                  AND e.enumlabel = 'SUBMITTED'
            ) INTO has_upper_submitted;

            SELECT EXISTS (
                SELECT 1
                FROM pg_type t
                JOIN pg_enum e ON e.enumtypid = t.oid
                WHERE t.typname = 'bi_weekly_questionnaire_status'
                  AND e.enumlabel = 'submitted'
            ) INTO has_lower_submitted;

            IF has_upper_submitted AND NOT has_lower_submitted THEN
                ALTER TYPE bi_weekly_questionnaire_status RENAME VALUE 'SUBMITTED' TO 'submitted';
            END IF;

            SELECT EXISTS (
                SELECT 1
                FROM pg_type t
                JOIN pg_enum e ON e.enumtypid = t.oid
                WHERE t.typname = 'bi_weekly_questionnaire_status'
                  AND e.enumlabel = 'DRAFT'
            ) INTO has_upper_draft;

            SELECT EXISTS (
                SELECT 1
                FROM pg_type t
                JOIN pg_enum e ON e.enumtypid = t.oid
                WHERE t.typname = 'bi_weekly_questionnaire_status'
                  AND e.enumlabel = 'draft'
            ) INTO has_lower_draft;

            IF has_upper_draft AND NOT has_lower_draft THEN
                ALTER TYPE bi_weekly_questionnaire_status RENAME VALUE 'DRAFT' TO 'draft';
            END IF;
        END $$;
        """
    )


def downgrade() -> None:
    op.execute(
        """
        DO $$
        DECLARE
            has_upper_submitted boolean;
            has_lower_submitted boolean;
            has_upper_draft boolean;
            has_lower_draft boolean;
        BEGIN
            SELECT EXISTS (
                SELECT 1
                FROM pg_type t
                JOIN pg_enum e ON e.enumtypid = t.oid
                WHERE t.typname = 'bi_weekly_questionnaire_status'
                  AND e.enumlabel = 'SUBMITTED'
            ) INTO has_upper_submitted;

            SELECT EXISTS (
                SELECT 1
                FROM pg_type t
                JOIN pg_enum e ON e.enumtypid = t.oid
                WHERE t.typname = 'bi_weekly_questionnaire_status'
                  AND e.enumlabel = 'submitted'
            ) INTO has_lower_submitted;

            IF has_lower_submitted AND NOT has_upper_submitted THEN
                ALTER TYPE bi_weekly_questionnaire_status RENAME VALUE 'submitted' TO 'SUBMITTED';
            END IF;

            SELECT EXISTS (
                SELECT 1
                FROM pg_type t
                JOIN pg_enum e ON e.enumtypid = t.oid
                WHERE t.typname = 'bi_weekly_questionnaire_status'
                  AND e.enumlabel = 'DRAFT'
            ) INTO has_upper_draft;

            SELECT EXISTS (
                SELECT 1
                FROM pg_type t
                JOIN pg_enum e ON e.enumtypid = t.oid
                WHERE t.typname = 'bi_weekly_questionnaire_status'
                  AND e.enumlabel = 'draft'
            ) INTO has_lower_draft;

            IF has_lower_draft AND NOT has_upper_draft THEN
                ALTER TYPE bi_weekly_questionnaire_status RENAME VALUE 'draft' TO 'DRAFT';
            END IF;
        END $$;
        """
    )
