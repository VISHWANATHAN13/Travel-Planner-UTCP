import {
  useEffect,
  useState,
} from "react";

import {
  createConversation,
  deleteConversation,
  getConversation,
  sendPersistentChatMessage,
} from "../../api/chatApi";

import ResponseCard from "../../components/chat/ResponseCard";
import useAnonymousSession from "../../hooks/useAnonymousSession";


export default function ChatPage({
  user,
  onLogout,
}) {
  const {
    conversationId,
    rememberConversation,
    forgetConversation,
  } = useAnonymousSession(user.id);

  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [latestResponse, setLatestResponse] =
    useState(null);
  const [conversationTitle, setConversationTitle] =
    useState("New trip");

  const [isInitializing, setIsInitializing] =
    useState(true);
  const [isLoading, setIsLoading] =
    useState(false);
  const [error, setError] = useState("");


  function applyConversation(state) {
    setMessages(state.messages ?? []);
    setLatestResponse(state.latest_response ?? null);
    setConversationTitle(state.title ?? "New trip");
  }


  useEffect(() => {
    let cancelled = false;

    async function initializeConversation() {
      setIsInitializing(true);
      setError("");

      try {
        let state;

        if (conversationId) {
          try {
            state = await getConversation(
              conversationId,
            );
          } catch (requestError) {
            if (requestError.status === 401) {
              await onLogout();
              return;
            }

            if (requestError.status !== 404) {
              throw requestError;
            }

            forgetConversation();
            state = await createConversation();
          }
        } else {
          state = await createConversation();
        }

        if (!cancelled) {
          rememberConversation(state.id);
          applyConversation(state);
        }
      } catch (requestError) {
        if (!cancelled) {
          setError(
            requestError.message ||
              "Could not restore the conversation.",
          );
        }
      } finally {
        if (!cancelled) {
          setIsInitializing(false);
        }
      }
    }

    initializeConversation();

    return () => {
      cancelled = true;
    };

    // This should run only when ChatPage is mounted.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);


  async function handleSubmit(event) {
    event.preventDefault();

    const message = input.trim();

    if (
      !message ||
      isLoading ||
      !conversationId
    ) {
      return;
    }

    const temporaryMessageId =
      `temporary-${crypto.randomUUID()}`;

    setMessages((currentMessages) => [
      ...currentMessages,
      {
        id: temporaryMessageId,
        role: "user",
        content: message,
      },
    ]);

    setInput("");
    setError("");
    setIsLoading(true);

    try {
      const state =
        await sendPersistentChatMessage(
          conversationId,
          message,
        );

      applyConversation(state);
    } catch (requestError) {
      if (requestError.status === 401) {
        await onLogout();
        return;
      }

      setError(
        requestError.message ||
          "Could not send the message.",
      );
    } finally {
      setIsLoading(false);
    }
  }


  async function handleNewTrip() {
    if (isLoading || isInitializing) {
      return;
    }

    const confirmed = window.confirm(
      "Delete this conversation and start a new trip?",
    );

    if (!confirmed) {
      return;
    }

    setIsLoading(true);
    setError("");

    try {
      if (conversationId) {
        try {
          await deleteConversation(
            conversationId,
          );
        } catch (requestError) {
          if (requestError.status === 401) {
            await onLogout();
            return;
          }

          if (requestError.status !== 404) {
            throw requestError;
          }
        }
      }

      forgetConversation();

      const state = await createConversation();

      rememberConversation(state.id);
      applyConversation(state);
      setInput("");
    } catch (requestError) {
      if (requestError.status === 401) {
        await onLogout();
        return;
      }

      setError(
        requestError.message ||
          "Could not start a new trip.",
      );
    } finally {
      setIsLoading(false);
    }
  }


  if (isInitializing) {
    return (
      <main className="chat-page">
        <section className="chat-container">
          <p>Restoring your conversation…</p>
        </section>
      </main>
    );
  }


  return (
    <main className="chat-page">
      <section className="chat-container">
        <header className="chat-header">
          <div className="user-session-bar">
            <div>
              <span>{user.email}</span>

              <code>
                User ID: {user.id}
              </code>

              <small>
                Role: {user.role}
              </small>
            </div>

            <button
              type="button"
              className="logout-button"
              onClick={onLogout}
              disabled={isLoading}
            >
              Logout
            </button>
          </div>

          <div className="chat-header-row">
            <div>
              <p className="eyebrow">
                UTCP travel assistant
              </p>

              <h1>Plan a city trip</h1>
            </div>

            <button
              type="button"
              className="new-trip-button"
              onClick={handleNewTrip}
              disabled={
                isLoading ||
                isInitializing
              }
            >
              New trip
            </button>
          </div>

          <p>
            Describe your trip naturally. I will ask
            for anything important that is missing.
          </p>

          <small className="conversation-title">
            {conversationTitle}
          </small>
        </header>

        <div
          className="message-list"
          aria-live="polite"
        >
          {messages.map((message) => (
            <div
              key={message.id}
              className={
                `message ${message.role}`
              }
            >
              {message.content}
            </div>
          ))}

          {isLoading && (
            <div className="message assistant loading">
              Thinking…
            </div>
          )}
        </div>

        <form
          className="chat-composer"
          onSubmit={handleSubmit}
        >
          <textarea
            value={input}
            onChange={(event) =>
              setInput(event.target.value)
            }
            placeholder={
              "Plan a three-day Chennai trip..."
            }
            rows="3"
            disabled={isLoading}
          />

          <button
            type="submit"
            disabled={
              isLoading ||
              !input.trim() ||
              !conversationId
            }
          >
            Send
          </button>
        </form>

        {error && (
          <p className="error" role="alert">
            {error}
          </p>
        )}

        {latestResponse?.status === "ready" && (
          <ResponseCard
            response={latestResponse}
            onOptionSelect={setInput}
          />
        )}
      </section>
    </main>
  );
}