import { apiClient } from "./client";

export type MessageThreadType = "help_request" | "direct";

export type MessageThreadItem = {
  id: string;
  subject: string | null;
  created_at: string;
  participant_a_id: string;
  participant_b_id: string;
  thread_type: MessageThreadType;
  counterpart_id: string;
  counterpart_role: string;
  counterpart_label: string;
  last_message_preview: string | null;
  last_message_at: string | null;
  unread_count: number;
  assistance_request_id?: string | null;
};

export type MessageItem = {
  id: string;
  sender_id: string;
  recipient_id: string;
  thread_id: string | null;
  body: string;
  is_read: boolean;
  created_at: string;
  message_type: "help_request" | "direct" | "reply";
};

export type MessageThreadDetailResponse = {
  thread: MessageThreadItem;
  messages: MessageItem[];
};

function localeHeaders(locale: "ar" | "en") {
  return { headers: { "x-lang": locale } };
}

export async function createOrGetThread(params: {
  threadType: MessageThreadType;
  locale: "ar" | "en";
  recipientId?: string;
  studentUserId?: string;
  assistanceRequestId?: string;
  subject?: string;
  initialBody?: string;
}) {
  const response = await apiClient.post<MessageThreadItem>(
    "/messages/threads",
    {
      thread_type: params.threadType,
      recipient_id: params.recipientId,
      student_user_id: params.studentUserId,
      assistance_request_id: params.assistanceRequestId,
      subject: params.subject,
      initial_body: params.initialBody,
    },
    localeHeaders(params.locale),
  );
  return response.data;
}

export async function listThreads(params: {
  locale: "ar" | "en";
  threadType?: MessageThreadType;
}) {
  const response = await apiClient.get<{ items: MessageThreadItem[] }>("/messages/threads", {
    ...localeHeaders(params.locale),
    params: {
      thread_type: params.threadType,
    },
  });
  return response.data.items;
}

export async function getThreadDetail(params: { threadId: string; locale: "ar" | "en" }) {
  const response = await apiClient.get<MessageThreadDetailResponse>(
    `/messages/threads/${params.threadId}`,
    localeHeaders(params.locale),
  );
  return response.data;
}

export async function replyToThread(params: {
  threadId: string;
  body: string;
  locale: "ar" | "en";
}) {
  const response = await apiClient.post<MessageItem>(
    `/messages/threads/${params.threadId}/reply`,
    { body: params.body },
    localeHeaders(params.locale),
  );
  return response.data;
}

export async function markMessageRead(params: { messageId: string; locale: "ar" | "en" }) {
  const response = await apiClient.patch<{ id: string; is_read: boolean }>(
    `/messages/${params.messageId}/read`,
    {},
    localeHeaders(params.locale),
  );
  return response.data;
}
