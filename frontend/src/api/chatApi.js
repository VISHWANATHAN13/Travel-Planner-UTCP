import { apiRequest } from "./client";

export function createConversation() {
  return apiRequest("/chat/conversations", {
    method: "POST",
  });
}

export function getConversation(
  conversationId,
) {
  return apiRequest(
    `/chat/conversations/${conversationId}`,
  );
}

export function sendPersistentChatMessage(
  conversationId,
  message,
) {
  return apiRequest(
    `/chat/conversations/${conversationId}/messages`,
    {
      method: "POST",
      body: JSON.stringify({
        message,
      }),
    },
  );
}

export function deleteConversation(
  conversationId,
) {
  return apiRequest(
    `/chat/conversations/${conversationId}`,
    {
      method: "DELETE",
    },
  );
}