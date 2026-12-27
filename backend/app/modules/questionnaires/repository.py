from datetime import date, datetime, timedelta, timezone
from uuid import UUID

from sqlalchemy import and_, desc, func, select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.models.classroom import Classroom, ClassroomEnrollment
from app.db.models.links import StudentPsychologistLink
from app.db.models.psychologist import BiWeeklyQuestionnaire, BiWeeklyQuestionnaireStatus
from app.db.models.teacher import AssistanceRequestStatus, TeacherAssistanceRequest
from app.db.models.study import StudentScreening
from app.db.models.users import User


def get_user(session: Session, user_id: UUID) -> User | None:
    return session.get(User, user_id)


def get_psychologist_for_student(session: Session, student_id: UUID) -> UUID | None:
    stmt = (
        select(StudentPsychologistLink.psychologist_user_id)
        .where(StudentPsychologistLink.student_user_id == student_id)
        .order_by(StudentPsychologistLink.created_at.asc())
        .limit(1)
    )
    return session.scalar(stmt)


def get_questionnaire_by_id(session: Session, questionnaire_id: UUID) -> BiWeeklyQuestionnaire | None:
    return session.get(BiWeeklyQuestionnaire, questionnaire_id)


def upsert_questionnaire(
    session: Session,
    *,
    questionnaire_id: UUID | None,
    teacher_id: UUID,
    student_id: UUID,
    psychologist_id: UUID | None,
    period_start: date,
    period_end: date,
    responses: dict,
    status: BiWeeklyQuestionnaireStatus,
) -> BiWeeklyQuestionnaire:
    record = None
    if questionnaire_id is not None:
        record = get_questionnaire_by_id(session, questionnaire_id)

    if record is None:
        record = BiWeeklyQuestionnaire(
            teacher_id=teacher_id,
            student_id=student_id,
            psychologist_id=psychologist_id,
            period_start=period_start,
            period_end=period_end,
            responses=responses,
            status=status,
        )
        session.add(record)
    else:
        record.teacher_id = teacher_id
        record.student_id = student_id
        record.psychologist_id = psychologist_id
        record.period_start = period_start
        record.period_end = period_end
        record.responses = responses
        record.status = status
        session.add(record)

    if status == BiWeeklyQuestionnaireStatus.SUBMITTED:
        record.submitted_at = datetime.now(timezone.utc)
    else:
        record.submitted_at = None

    session.flush()
    return record


def list_teacher_questionnaires(session: Session, teacher_id: UUID) -> list[BiWeeklyQuestionnaire]:
    stmt = (
        select(BiWeeklyQuestionnaire)
        .where(BiWeeklyQuestionnaire.teacher_id == teacher_id)
        .order_by(BiWeeklyQuestionnaire.created_at.desc())
    )
    return list(session.scalars(stmt))


def list_psychologist_submitted_questionnaires(session: Session, psychologist_id: UUID) -> list[BiWeeklyQuestionnaire]:
    stmt = (
        select(BiWeeklyQuestionnaire)
        .where(
            BiWeeklyQuestionnaire.psychologist_id == psychologist_id,
            BiWeeklyQuestionnaire.status == BiWeeklyQuestionnaireStatus.SUBMITTED,
        )
        .order_by(desc(BiWeeklyQuestionnaire.submitted_at), desc(BiWeeklyQuestionnaire.created_at))
    )
    return list(session.scalars(stmt))


def is_student_linked_to_psychologist(session: Session, student_id: UUID, psychologist_id: UUID) -> bool:
    stmt = select(StudentPsychologistLink).where(
        StudentPsychologistLink.student_user_id == student_id,
        StudentPsychologistLink.psychologist_user_id == psychologist_id,
    )
    return session.scalar(stmt) is not None


def list_teacher_student_ids(session: Session, teacher_id: UUID) -> list[UUID]:
    if settings.classroom_system_enabled:
        stmt = (
            select(ClassroomEnrollment.student_id)
            .join(Classroom, Classroom.id == ClassroomEnrollment.classroom_id)
            .where(
                Classroom.teacher_id == teacher_id,
                Classroom.is_active.is_(True),
                ClassroomEnrollment.is_active.is_(True),
            )
            .distinct()
        )
        return list(session.scalars(stmt))

    questionnaire_stmt = select(BiWeeklyQuestionnaire.student_id).where(BiWeeklyQuestionnaire.teacher_id == teacher_id)
    request_stmt = select(TeacherAssistanceRequest.student_user_id).where(
        and_(
            TeacherAssistanceRequest.tutor_user_id == teacher_id,
            TeacherAssistanceRequest.status != AssistanceRequestStatus.REQUESTED,
        )
    )
    screening_stmt = select(StudentScreening.user_id)

    seen: set[UUID] = set()
    student_ids: list[UUID] = []
    for student_id in (
        list(session.scalars(questionnaire_stmt))
        + list(session.scalars(request_stmt))
        + list(session.scalars(screening_stmt))
    ):
        if student_id in seen:
            continue
        seen.add(student_id)
        student_ids.append(student_id)
    return student_ids


def get_latest_teacher_student_questionnaire(
    session: Session, teacher_id: UUID, student_id: UUID
) -> BiWeeklyQuestionnaire | None:
    stmt = (
        select(BiWeeklyQuestionnaire)
        .where(BiWeeklyQuestionnaire.teacher_id == teacher_id, BiWeeklyQuestionnaire.student_id == student_id)
        .order_by(BiWeeklyQuestionnaire.created_at.desc())
    )
    return session.scalar(stmt)


def has_submitted_questionnaire_last_14_days(session: Session, teacher_id: UUID, student_id: UUID) -> bool:
    threshold = datetime.now(timezone.utc) - timedelta(days=14)
    stmt = select(func.count(BiWeeklyQuestionnaire.id)).where(
        BiWeeklyQuestionnaire.teacher_id == teacher_id,
        BiWeeklyQuestionnaire.student_id == student_id,
        BiWeeklyQuestionnaire.submitted_at.is_not(None),
        BiWeeklyQuestionnaire.submitted_at >= threshold,
    )
    return (session.scalar(stmt) or 0) > 0


def get_due_student_count_for_teacher(session: Session, teacher_id: UUID) -> int:
    student_ids = list_teacher_student_ids(session, teacher_id)
    if not student_ids:
        return 0

    due_count = 0
    for student_id in student_ids:
        latest = get_latest_teacher_student_questionnaire(session, teacher_id, student_id)
        if latest is not None and latest.status == BiWeeklyQuestionnaireStatus.DRAFT:
            continue
        if not has_submitted_questionnaire_last_14_days(session, teacher_id, student_id):
            due_count += 1
    return due_count
