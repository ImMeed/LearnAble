from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class MessageThreadCreateRequest(BaseModel):
    thread_type: str = Field(pattern=r"^(help_request|direct)$")
    recipient_id: UUID | None = None
    student_user_id: UUID | None = None
    assistance_request_id: UUID | None = None
    subject: str | None = Field(default=None, max_length=255)
    initial_body: str | None = Field(default=None, min_length=1, max_length=2000)


class MessageThreadItem(BaseModel):
    id: UUID
    subject: str | None
    created_at: datetime
    participant_a_id: UUID
    participant_b_id: UUID
    thread_type: str
    counterpart_id: UUID
    counterpart_role: str
    counterpart_label: str
    last_message_preview: str | None
    last_message_at: datetime | None
    unread_count: int
    assistance_request_id: UUID | None = None


class MessageThreadListResponse(BaseModel):
    items: list[MessageThreadItem]


class MessageItem(BaseModel):
    id: UUID
    sender_id: UUID
    recipient_id: UUID
    thread_id: UUID | None
    body: str
    is_read: bool
    created_at: datetime
    message_type: str


class MessageThreadDetailResponse(BaseModel):
    thread: MessageThreadItem
    messages: list[MessageItem]


class MessageReplyRequest(BaseModel):
    body: str = Field(min_length=1, max_length=2000)


class MessageReadResponse(BaseModel):
    id: UUID
    is_read: bool
