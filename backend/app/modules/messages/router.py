from uuid import UUID

from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.orm import Session

from app.core.i18n import get_request_locale
from app.core.roles import UserRole, require_roles
from app.core.security import CurrentUser
from app.db.session import get_db_session
from app.modules.messages.schemas import (
    MessageItem,
    MessageReadResponse,
    MessageReplyRequest,
    MessageThreadCreateRequest,
    MessageThreadDetailResponse,
    MessageThreadItem,
    MessageThreadListResponse,
)
from app.modules.messages.service import (
    create_or_get_thread,
    get_thread_messages,
    list_threads,
    mark_message_read,
    reply_to_thread,
)

router = APIRouter(prefix="/messages", tags=["messages"])


@router.post("/threads", response_model=MessageThreadItem)
def post_thread(
    payload: MessageThreadCreateRequest,
    request: Request,
    current_user: CurrentUser = Depends(
        require_roles(UserRole.ROLE_TUTOR, UserRole.ROLE_STUDENT, UserRole.ROLE_PARENT)
    ),
    session: Session = Depends(get_db_session),
) -> MessageThreadItem:
    return create_or_get_thread(session, payload, current_user, get_request_locale(request))


@router.get("/threads", response_model=MessageThreadListResponse)
def get_threads(
    request: Request,
    thread_type: str | None = Query(default=None, pattern=r"^(help_request|direct)$"),
    current_user: CurrentUser = Depends(
        require_roles(UserRole.ROLE_TUTOR, UserRole.ROLE_STUDENT, UserRole.ROLE_PARENT)
    ),
    session: Session = Depends(get_db_session),
) -> MessageThreadListResponse:
    return list_threads(session, current_user, get_request_locale(request), thread_type)


@router.get("/threads/{thread_id}", response_model=MessageThreadDetailResponse)
def get_thread(
    thread_id: UUID,
    request: Request,
    current_user: CurrentUser = Depends(
        require_roles(UserRole.ROLE_TUTOR, UserRole.ROLE_STUDENT, UserRole.ROLE_PARENT)
    ),
    session: Session = Depends(get_db_session),
) -> MessageThreadDetailResponse:
    return get_thread_messages(session, thread_id, current_user, get_request_locale(request))


@router.post("/threads/{thread_id}/reply", response_model=MessageItem)
def post_reply(
    thread_id: UUID,
    payload: MessageReplyRequest,
    request: Request,
    current_user: CurrentUser = Depends(
        require_roles(UserRole.ROLE_TUTOR, UserRole.ROLE_STUDENT, UserRole.ROLE_PARENT)
    ),
    session: Session = Depends(get_db_session),
) -> MessageItem:
    return reply_to_thread(session, thread_id, payload, current_user, get_request_locale(request))


@router.patch("/{message_id}/read", response_model=MessageReadResponse)
def patch_read(
    message_id: UUID,
    request: Request,
    current_user: CurrentUser = Depends(
        require_roles(UserRole.ROLE_TUTOR, UserRole.ROLE_STUDENT, UserRole.ROLE_PARENT)
    ),
    session: Session = Depends(get_db_session),
) -> MessageReadResponse:
    return mark_message_read(session, message_id, current_user, get_request_locale(request))
