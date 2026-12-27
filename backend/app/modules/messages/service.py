from fastapi import status
from sqlalchemy.orm import Session

from app.core.i18n import localized_http_exception
from app.core.roles import UserRole
from app.core.security import CurrentUser
from app.db.models.messages import MessageThread, MessageThreadType, MessageType
from app.db.models.users import User
from app.modules.messages import repository
from app.modules.messages.schemas import (
    MessageItem,
    MessageReadResponse,
    MessageReplyRequest,
    MessageThreadCreateRequest,
    MessageThreadDetailResponse,
    MessageThreadItem,
    MessageThreadListResponse,
)


def _normalized_pair(user_a, user_b):
    if str(user_a) <= str(user_b):
        return user_a, user_b
    return user_b, user_a


def _counterpart_user(thread: MessageThread, current_user_id, session: Session) -> User:
    counterpart_id = thread.participant_b_id if thread.participant_a_id == current_user_id else thread.participant_a_id
    counterpart = repository.get_user(session, counterpart_id)
    if counterpart is None:
        raise localized_http_exception(status.HTTP_404_NOT_FOUND, "USER_NOT_FOUND", "en")
    return counterpart


def _to_message_item(record) -> MessageItem:
    return MessageItem(
        id=record.id,
        sender_id=record.sender_id,
        recipient_id=record.recipient_id,
        thread_id=record.thread_id,
        body=record.body,
        is_read=record.is_read,
        created_at=record.created_at,
        message_type=record.message_type.value,
    )


def _to_thread_item(session: Session, thread: MessageThread, current_user: CurrentUser) -> MessageThreadItem:
    counterpart = _counterpart_user(thread, current_user.user_id, session)
    last_message = repository.get_last_message_in_thread(session, thread_id=thread.id)
    unread_count = repository.count_unread_in_thread_for_user(session, thread_id=thread.id, user_id=current_user.user_id)
    assistance = repository.get_assistance_request_by_thread(session, thread_id=thread.id)

    label = counterpart.email.split("@", 1)[0] if counterpart.email else str(counterpart.id)
    preview = last_message.body[:120] if last_message is not None else None
    return MessageThreadItem(
        id=thread.id,
        subject=thread.subject,
        created_at=thread.created_at,
        participant_a_id=thread.participant_a_id,
        participant_b_id=thread.participant_b_id,
        thread_type=thread.thread_type.value,
        counterpart_id=counterpart.id,
        counterpart_role=str(counterpart.role),
        counterpart_label=label,
        last_message_preview=preview,
        last_message_at=last_message.created_at if last_message is not None else None,
        unread_count=unread_count,
        assistance_request_id=assistance.id if assistance is not None else None,
    )


def _ensure_can_direct_message(
    session: Session,
    *,
    current_user: CurrentUser,
    recipient: User,
    locale: str,
) -> None:
    if current_user.role == UserRole.ROLE_TUTOR:
        if recipient.role == UserRole.ROLE_STUDENT:
            if not repository.is_student_in_teacher_scope(
                session,
                teacher_id=current_user.user_id,
                student_id=recipient.id,
            ):
                raise localized_http_exception(status.HTTP_403_FORBIDDEN, "FORBIDDEN", locale)
            return
        if recipient.role == UserRole.ROLE_PARENT:
            if not repository.is_parent_linked_to_teacher(
                session,
                parent_id=recipient.id,
                teacher_id=current_user.user_id,
            ):
                raise localized_http_exception(status.HTTP_403_FORBIDDEN, "FORBIDDEN", locale)
            return
        raise localized_http_exception(status.HTTP_403_FORBIDDEN, "FORBIDDEN", locale)

    if current_user.role == UserRole.ROLE_PARENT:
        if recipient.role != UserRole.ROLE_TUTOR:
            raise localized_http_exception(status.HTTP_403_FORBIDDEN, "FORBIDDEN", locale)
        return

    raise localized_http_exception(status.HTTP_403_FORBIDDEN, "FORBIDDEN", locale)


def create_or_get_thread(
    session: Session,
    payload: MessageThreadCreateRequest,
    current_user: CurrentUser,
    locale: str,
) -> MessageThreadItem:
    thread_type = MessageThreadType(payload.thread_type)

    if thread_type == MessageThreadType.DIRECT:
        recipient_id = payload.recipient_id
        if current_user.role == UserRole.ROLE_PARENT:
            recipient_id = repository.resolve_parent_primary_teacher(
                session,
                parent_id=current_user.user_id,
                student_user_id=payload.student_user_id,
            )
            if recipient_id is None:
                raise localized_http_exception(status.HTTP_404_NOT_FOUND, "USER_NOT_FOUND", locale)

        if recipient_id is None:
            raise localized_http_exception(status.HTTP_422_UNPROCESSABLE_ENTITY, "VALIDATION_ERROR", locale)

        recipient = repository.get_user(session, recipient_id)
        if recipient is None:
            raise localized_http_exception(status.HTTP_404_NOT_FOUND, "USER_NOT_FOUND", locale)

        _ensure_can_direct_message(session, current_user=current_user, recipient=recipient, locale=locale)

        participant_a_id, participant_b_id = _normalized_pair(current_user.user_id, recipient.id)
        thread = repository.find_direct_thread(session, participant_a_id, participant_b_id)
        if thread is None:
            thread = repository.create_thread(
                session,
                participant_a_id=participant_a_id,
                participant_b_id=participant_b_id,
                thread_type=MessageThreadType.DIRECT,
                subject=payload.subject,
            )

        if payload.initial_body:
            repository.create_message(
                session,
                sender_id=current_user.user_id,
                recipient_id=recipient.id,
                thread_id=thread.id,
                body=payload.initial_body.strip(),
                message_type=MessageType.DIRECT,
            )

        session.commit()
        return _to_thread_item(session, thread, current_user)

    if payload.assistance_request_id is None:
        raise localized_http_exception(status.HTTP_422_UNPROCESSABLE_ENTITY, "VALIDATION_ERROR", locale)

    assistance = repository.get_assistance_request(session, payload.assistance_request_id)
    if assistance is None:
        raise localized_http_exception(status.HTTP_404_NOT_FOUND, "ASSISTANCE_REQUEST_NOT_FOUND", locale)

    if current_user.role == UserRole.ROLE_TUTOR:
        if assistance.tutor_user_id not in (None, current_user.user_id):
            raise localized_http_exception(status.HTTP_403_FORBIDDEN, "FORBIDDEN", locale)
        tutor_user_id = current_user.user_id
    elif current_user.role == UserRole.ROLE_STUDENT:
        if assistance.student_user_id != current_user.user_id:
            raise localized_http_exception(status.HTTP_403_FORBIDDEN, "FORBIDDEN", locale)
        if assistance.tutor_user_id is None:
            raise localized_http_exception(status.HTTP_403_FORBIDDEN, "FORBIDDEN", locale)
        tutor_user_id = assistance.tutor_user_id
    else:
        raise localized_http_exception(status.HTTP_403_FORBIDDEN, "FORBIDDEN", locale)

    if assistance.thread_id is not None:
        thread = repository.get_thread(session, assistance.thread_id)
        if thread is None:
            raise localized_http_exception(status.HTTP_404_NOT_FOUND, "THREAD_NOT_FOUND", locale)
        return _to_thread_item(session, thread, current_user)

    participant_a_id, participant_b_id = _normalized_pair(assistance.student_user_id, tutor_user_id)
    thread = repository.create_thread(
        session,
        participant_a_id=participant_a_id,
        participant_b_id=participant_b_id,
        thread_type=MessageThreadType.HELP_REQUEST,
        subject=payload.subject or assistance.topic,
    )

    assistance.tutor_user_id = tutor_user_id
    assistance.thread_id = thread.id
    session.add(assistance)

    repository.create_message(
        session,
        sender_id=assistance.student_user_id,
        recipient_id=tutor_user_id,
        thread_id=thread.id,
        body=assistance.message,
        message_type=MessageType.HELP_REQUEST,
    )

    session.commit()
    return _to_thread_item(session, thread, current_user)


def list_threads(session: Session, current_user: CurrentUser, locale: str, thread_type: str | None) -> MessageThreadListResponse:
    _ = locale
    resolved_type = MessageThreadType(thread_type) if thread_type else None
    threads = repository.list_threads_for_user(session, user_id=current_user.user_id, thread_type=resolved_type)
    items = [_to_thread_item(session, thread, current_user) for thread in threads]
    items.sort(key=lambda item: item.last_message_at or item.created_at, reverse=True)
    return MessageThreadListResponse(items=items)


def get_thread_messages(session: Session, thread_id, current_user: CurrentUser, locale: str) -> MessageThreadDetailResponse:
    thread = repository.get_thread(session, thread_id)
    if thread is None:
        raise localized_http_exception(status.HTTP_404_NOT_FOUND, "THREAD_NOT_FOUND", locale)

    if current_user.user_id not in (thread.participant_a_id, thread.participant_b_id):
        raise localized_http_exception(status.HTTP_403_FORBIDDEN, "FORBIDDEN", locale)

    messages = repository.list_thread_messages(session, thread.id)
    return MessageThreadDetailResponse(
        thread=_to_thread_item(session, thread, current_user),
        messages=[_to_message_item(item) for item in messages],
    )


def reply_to_thread(session: Session, thread_id, payload: MessageReplyRequest, current_user: CurrentUser, locale: str) -> MessageItem:
    thread = repository.get_thread(session, thread_id)
    if thread is None:
        raise localized_http_exception(status.HTTP_404_NOT_FOUND, "THREAD_NOT_FOUND", locale)

    if current_user.user_id not in (thread.participant_a_id, thread.participant_b_id):
        raise localized_http_exception(status.HTTP_403_FORBIDDEN, "FORBIDDEN", locale)

    recipient_id = thread.participant_b_id if thread.participant_a_id == current_user.user_id else thread.participant_a_id
    message_type = MessageType.REPLY if thread.thread_type == MessageThreadType.HELP_REQUEST else MessageType.DIRECT
    record = repository.create_message(
        session,
        sender_id=current_user.user_id,
        recipient_id=recipient_id,
        thread_id=thread.id,
        body=payload.body.strip(),
        message_type=message_type,
    )

    if thread.thread_type == MessageThreadType.HELP_REQUEST:
        assistance = repository.get_assistance_request_by_thread(session, thread_id=thread.id)
        if assistance is not None and current_user.role == UserRole.ROLE_TUTOR:
            assistance.tutor_user_id = current_user.user_id
            session.add(assistance)

    session.commit()
    return _to_message_item(record)


def mark_message_read(session: Session, message_id, current_user: CurrentUser, locale: str) -> MessageReadResponse:
    record = repository.get_message_for_recipient(session, message_id=message_id, recipient_id=current_user.user_id)
    if record is None:
        raise localized_http_exception(status.HTTP_404_NOT_FOUND, "MESSAGE_NOT_FOUND", locale)

    record.is_read = True
    session.add(record)
    session.commit()
    return MessageReadResponse(id=record.id, is_read=record.is_read)
