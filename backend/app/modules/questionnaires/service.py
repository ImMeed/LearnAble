from datetime import date
from uuid import UUID

from fastapi import status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.i18n import localized_http_exception
from app.core.roles import UserRole
from app.core.security import CurrentUser
from app.modules.classrooms.scope import ensure_teacher_student_scope
from app.modules.questionnaires import repository
from app.modules.questionnaires.schemas import (
    PsychologistInboxItem,
    PsychologistInboxResponse,
    QuestionnaireCreateRequest,
    QuestionnaireDetailResponse,
    QuestionnaireItem,
    TeacherQuestionnaireListResponse,
    TeacherStudentQuestionnaireStatus,
)
from app.db.models.psychologist import BiWeeklyQuestionnaireStatus


def _validate_period(period_start: date, period_end: date, locale: str) -> None:
    if period_start > period_end:
        raise localized_http_exception(status.HTTP_422_UNPROCESSABLE_ENTITY, "VALIDATION_ERROR", locale)


def _validate_submitted_responses(payload: QuestionnaireCreateRequest, locale: str) -> None:
    if payload.status != BiWeeklyQuestionnaireStatus.SUBMITTED.value:
        return

    sections = [
        payload.responses.section1_attention_focus,
        payload.responses.section2_reading_language,
        payload.responses.section3_emotional_social,
    ]
    for section in sections:
        if None in (section.q1, section.q2, section.q3, section.q4):
            raise localized_http_exception(status.HTTP_422_UNPROCESSABLE_ENTITY, "VALIDATION_ERROR", locale)


def _questionnaire_item(record) -> QuestionnaireItem:
    return QuestionnaireItem(
        id=record.id,
        teacher_id=record.teacher_id,
        student_id=record.student_id,
        psychologist_id=record.psychologist_id,
        period_start=record.period_start,
        period_end=record.period_end,
        responses=record.responses,
        status=record.status.value,
        submitted_at=record.submitted_at,
        created_at=record.created_at,
    )


def _user_label(email: str | None, user_id: UUID) -> str:
    if email:
        return email.split("@", 1)[0]
    return str(user_id)


def _has_concern(record) -> bool:
    responses = record.responses or {}
    for section_key in ("section1_attention_focus", "section2_reading_language"):
        section = responses.get(section_key) or {}
        for field_key in ("q1", "q2", "q3", "q4"):
            value = section.get(field_key)
            if isinstance(value, int) and value <= 2:
                return True
    return False


def create_or_submit_questionnaire(
    session: Session,
    payload: QuestionnaireCreateRequest,
    current_user: CurrentUser,
    locale: str,
) -> QuestionnaireItem:
    _validate_period(payload.period_start, payload.period_end, locale)
    _validate_submitted_responses(payload, locale)

    student = repository.get_user(session, payload.student_id)
    if student is None:
        raise localized_http_exception(status.HTTP_404_NOT_FOUND, "USER_NOT_FOUND", locale)

    if settings.classroom_system_enabled and current_user.role == UserRole.ROLE_TUTOR:
        ensure_teacher_student_scope(session, current_user.user_id, payload.student_id, locale)

    if payload.questionnaire_id is not None:
        existing = repository.get_questionnaire_by_id(session, payload.questionnaire_id)
        if existing is None:
            raise localized_http_exception(status.HTTP_404_NOT_FOUND, "QUESTIONNAIRE_NOT_FOUND", locale)
        if existing.teacher_id != current_user.user_id:
            raise localized_http_exception(status.HTTP_403_FORBIDDEN, "QUESTIONNAIRE_ACCESS_DENIED", locale)

    psychologist_id = repository.get_psychologist_for_student(session, payload.student_id)

    record = repository.upsert_questionnaire(
        session,
        questionnaire_id=payload.questionnaire_id,
        teacher_id=current_user.user_id,
        student_id=payload.student_id,
        psychologist_id=psychologist_id,
        period_start=payload.period_start,
        period_end=payload.period_end,
        responses=payload.responses.model_dump(mode="json"),
        status=BiWeeklyQuestionnaireStatus(payload.status),
    )
    session.commit()
    return _questionnaire_item(record)


def list_teacher_questionnaires(session: Session, current_user: CurrentUser) -> TeacherQuestionnaireListResponse:
    records = repository.list_teacher_questionnaires(session, current_user.user_id)
    student_ids = repository.list_teacher_student_ids(session, current_user.user_id)

    items = [_questionnaire_item(record) for record in records]

    students: list[TeacherStudentQuestionnaireStatus] = []
    for student_id in student_ids:
        student = repository.get_user(session, student_id)
        student_label = _user_label(student.email if student else None, student_id)
        latest = repository.get_latest_teacher_student_questionnaire(session, current_user.user_id, student_id)

        status_label = "Due"
        latest_id = None
        period_start = None
        period_end = None
        submitted_at = None

        if latest is not None:
            latest_id = latest.id
            period_start = latest.period_start
            period_end = latest.period_end
            submitted_at = latest.submitted_at
            if latest.status == BiWeeklyQuestionnaireStatus.DRAFT:
                status_label = "Draft"
            elif repository.has_submitted_questionnaire_last_14_days(session, current_user.user_id, student_id):
                status_label = "Submitted"
            else:
                status_label = "Due"

        students.append(
            TeacherStudentQuestionnaireStatus(
                student_id=student_id,
                student_label=student_label,
                status=status_label,
                latest_questionnaire_id=latest_id,
                period_start=period_start,
                period_end=period_end,
                submitted_at=submitted_at,
            )
        )

    return TeacherQuestionnaireListResponse(items=items, students=students)


def list_psychologist_inbox(session: Session, current_user: CurrentUser) -> PsychologistInboxResponse:
    records = repository.list_psychologist_submitted_questionnaires(session, current_user.user_id)

    items: list[PsychologistInboxItem] = []
    for record in records:
        teacher = repository.get_user(session, record.teacher_id)
        student = repository.get_user(session, record.student_id)
        items.append(
            PsychologistInboxItem(
                id=record.id,
                student_id=record.student_id,
                student_label=_user_label(student.email if student else None, record.student_id),
                teacher_id=record.teacher_id,
                teacher_label=_user_label(teacher.email if teacher else None, record.teacher_id),
                period_start=record.period_start,
                period_end=record.period_end,
                submitted_at=record.submitted_at or record.created_at,
                created_at=record.created_at,
                has_concern=_has_concern(record),
            )
        )

    return PsychologistInboxResponse(items=items)


def get_questionnaire_detail(
    session: Session,
    questionnaire_id: UUID,
    current_user: CurrentUser,
    locale: str,
) -> QuestionnaireDetailResponse:
    record = repository.get_questionnaire_by_id(session, questionnaire_id)
    if record is None:
        raise localized_http_exception(status.HTTP_404_NOT_FOUND, "QUESTIONNAIRE_NOT_FOUND", locale)

    if current_user.role == UserRole.ROLE_TUTOR:
        if record.teacher_id != current_user.user_id:
            raise localized_http_exception(status.HTTP_403_FORBIDDEN, "QUESTIONNAIRE_ACCESS_DENIED", locale)
    elif current_user.role == UserRole.ROLE_PSYCHOLOGIST:
        has_link = repository.is_student_linked_to_psychologist(session, record.student_id, current_user.user_id)
        if record.psychologist_id != current_user.user_id and not has_link:
            raise localized_http_exception(status.HTTP_403_FORBIDDEN, "QUESTIONNAIRE_ACCESS_DENIED", locale)
    else:
        raise localized_http_exception(status.HTTP_403_FORBIDDEN, "QUESTIONNAIRE_ACCESS_DENIED", locale)

    teacher = repository.get_user(session, record.teacher_id)
    student = repository.get_user(session, record.student_id)

    return QuestionnaireDetailResponse(
        questionnaire=_questionnaire_item(record),
        student_label=_user_label(student.email if student else None, record.student_id),
        teacher_label=_user_label(teacher.email if teacher else None, record.teacher_id),
    )
