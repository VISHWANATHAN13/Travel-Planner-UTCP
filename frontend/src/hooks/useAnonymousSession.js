import {
  useCallback,
  useState,
} from "react";


function storageKey(userId) {
  return (
    `travel-planner-conversation-id:${userId}`
  );
}


export default function useAnonymousSession(
  userId,
) {
  const [conversationId, setConversationId] =
    useState(() => {
      return localStorage.getItem(
        storageKey(userId),
      );
    });

  const rememberConversation = useCallback(
    (id) => {
      localStorage.setItem(
        storageKey(userId),
        id,
      );
      setConversationId(id);
    },
    [userId],
  );

  const forgetConversation = useCallback(() => {
    localStorage.removeItem(
      storageKey(userId),
    );
    setConversationId(null);
  }, [userId]);

  return {
    conversationId,
    rememberConversation,
    forgetConversation,
  };
}