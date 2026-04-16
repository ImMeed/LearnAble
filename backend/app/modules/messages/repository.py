from uuid import UUID

from sqlalchemy import and_, func, or_, select
from sqlalchemy.orm import Session

from app.db.models.classroom import Classroom, ClassroomEnrollment
from app.db.models.links import StudentParentLink
from app.db.models.messages import Message, MessageThread, MessageThreadType, MessageType
from app.db.models.teacher import TeacherAssistanceRequest
from app.db.models.users import User


def get_user(session: Session, user_id: UUID) -> User | None:
    return session.get(User, user_id)


def find_direct_thread(session: Session, participant_a_id: UUID, participant_b_id: UUID) -> MessageThread | None:
    stmt = (
        select(MessageThread)
        .where(
            MessageThread.thread_type == MessageThreadType.DIRECT,
            MessageThread.participant_a_id == participant_a_id,
            MessageThread.participant_b_id == participant_b_id,
        )
        .order_by(MessageThread.created_at.desc())
    )
    return session.scalar(stmt)


def create_thread(
    session: Session,
    *,
    participant_a_id: UUID,
    participant_b_id: UUID,
    thread_type: MessageThreadType,
    subject: str | None,
) -> MessageThread:
    record = MessageThread(
        participant_a_id=participant_a_id,
        participant_b_id=participant_b_id,
        thread_type=thread_type,
        subject=subject,
    )
    session.add(record)
    session.flush()
    return record


def list_threads_for_user(
    session: Session,
    *,
    user_id: UUID,
    thread_type: MessageThreadType | None,
) -> list[MessageThread]:
    filters = [
        or_(
            MessageThread.participant_a_id == user_id,
            MessageThread.participant_b_id == user_id,
        )
    ]
    if thread_type is not None:
        filters.append(MessageThread.thread_type == thread_type)
    stmt = select(MessageThread).where(and_(*filters)).order_by(MessageThread.created_at.desc())
    return list(session.scalars(stmt))


def get_thread(session: Session, thread_id: UUID) -> MessageThread | None:
    return session.get(MessageThread, thread_id)


def list_thread_messages(session: Session, thread_id: UUID) -> list[Message]:
    stmt = select(Message).where(Message.thread_id == thread_id).order_by(Message.created_at.asc())
    return list(session.scalars(stmt))


def create_message(
    session: Session,
    *,
    sender_id: UUID,
    recipient_id: UUID,
    thread_id: UUID,
    body: str,
    message_type: MessageType,
) -> Message:
    record = Message(
        sender_id=sender_id,
        recipient_id=recipient_id,
        thread_id=thread_id,
        body=body,
        message_type=message_type,
        is_read=False,
    )
    session.add(record)
    session.flush()
    return record


def count_unread_in_thread_for_user(session: Session, *, thread_id: UUID, user_id: UUID) -> int:
    stmt = select(func.count(Message.id)).where(
        Message.thread_id == thread_id,
        Message.recipient_id == user_id,
        Message.is_read.is_(False),
    )
    return int(session.scalar(stmt) or 0)


def get_last_message_in_thread(session: Session, *, thread_id: UUID) -> Message | None:
    stmt = select(Message).where(Message.thread_id == thread_id).order_by(Message.created_at.desc())
    return session.scalar(stmt)


def get_message_for_recipient(session: Session, *, message_id: UUID, recipient_id: UUID) -> Message | None:
    stmt = select(Message).where(Message.id == message_id, Message.recipient_id == recipient_id)
    return session.scalar(stmt)


def get_assistance_request(session: Session, assistance_request_id: UUID) -> TeacherAssistanceRequest | None:
    return session.get(TeacherAssistanceRequest, assistance_request_id)


def get_assistance_request_by_thread(session: Session, *, thread_id: UUID) -> TeacherAssistanceRequest | None:
    stmt = select(TeacherAssistanceRequest).where(TeacherAssistanceRequest.thread_id == thread_id)
    return session.scalar(stmt)


def is_student_in_teacher_scope(session: Session, *, teacher_id: UUID, student_id: UUID) -> bool:
    stmt = (
        select(ClassroomEnrollment.id)
        .join(Classroom, Classroom.id == ClassroomEnrollment.classroom_id)
        .where(
            Classroom.teacher_id == teacher_id,
            Classroom.is_active.is_(True),
            ClassroomEnrollment.student_id == student_id,
            ClassroomEnrollment.is_active.is_(True),
        )
    )
    return session.scalar(stmt) is not None


def is_parent_linked_to_teacher(session: Session, *, parent_id: UUID, teacher_id: UUID) -> bool:
    stmt = (
        select(StudentParentLink.parent_user_id)
        .join(ClassroomEnrollment, ClassroomEnrollment.student_id == StudentParentLink.student_user_id)
        .join(Classroom, Classroom.id == ClassroomEnrollment.classroom_id)
        .where(
            StudentParentLink.parent_user_id == parent_id,
            Classroom.teacher_id == teacher_id,
            Classroom.is_active.is_(True),
            ClassroomEnrollment.is_active.is_(True),
        )
        .limit(1)
    )
    return session.scalar(stmt) is not None


def resolve_parent_primary_teacher(
    session: Session,
    *,
    parent_id: UUID,
    student_user_id: UUID | None,
) -> UUID | None:
    filters = [
        StudentParentLink.parent_user_id == parent_id,
        Classroom.is_active.is_(True),
        ClassroomEnrollment.is_active.is_(True),
    ]
    if student_user_id is not None:
        filters.append(StudentParentLink.student_user_id == student_user_id)

    stmt = (
        select(Classroom.teacher_id)
        .select_from(StudentParentLink)
        .join(ClassroomEnrollment, ClassroomEnrollment.student_id == StudentParentLink.student_user_id)
        .join(Classroom, Classroom.id == ClassroomEnrollment.classroom_id)
        .where(and_(*filters))
        .order_by(ClassroomEnrollment.joined_at.desc(), Classroom.updated_at.desc())
        .limit(1)
    )
    return session.scalar(stmt)
