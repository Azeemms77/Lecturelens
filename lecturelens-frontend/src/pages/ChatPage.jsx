import { useEffect, useRef, useState } from "react";
import { sendChatMessage } from "../api";
import { useLecture } from "../context/LectureContext";

const SUGGESTIONS = [
  { icon: "📝", text: "Summarize the key points" },
  { icon: "🧠", text: "Quiz me on this" },
  { icon: "🔍", text: "Explain like I'm 5" },
  { icon: "📋", text: "List the important definitions" },
];

/* ── Lightweight inline markdown renderer for tutor responses ── */
function renderInline(text) {
  const parts = [];
  let remaining = text;
  let key = 0;

  while (remaining.length > 0) {
    // Bold: **text**
    const boldMatch = remaining.match(/\*\*(.+?)\*\*/);
    if (boldMatch) {
      const before = remaining.slice(0, boldMatch.index);
      if (before) parts.push(<span key={key++}>{before}</span>);
      parts.push(<strong key={key++} className="chat-bold">{boldMatch[1]}</strong>);
      remaining = remaining.slice(boldMatch.index + boldMatch[0].length);
      continue;
    }
    // Italic: *text*
    const italicMatch = remaining.match(/\*(.+?)\*/);
    if (italicMatch) {
      const before = remaining.slice(0, italicMatch.index);
      if (before) parts.push(<span key={key++}>{before}</span>);
      parts.push(<em key={key++} className="chat-italic">{italicMatch[1]}</em>);
      remaining = remaining.slice(italicMatch.index + italicMatch[0].length);
      continue;
    }
    parts.push(<span key={key++}>{remaining}</span>);
    break;
  }
  return parts;
}

function FormattedContent({ text, role }) {
  // User messages: plain text
  if (role === "user") {
    return <p className="msg-content">{text}</p>;
  }

  // Assistant messages: parse markdown
  const lines = text.split("\n");
  const elements = [];
  let key = 0;
  let listItems = [];

  function flushList() {
    if (listItems.length > 0) {
      elements.push(
        <ul key={key++} className="chat-list">
          {listItems.map((item, i) => (
            <li key={i}>{renderInline(item)}</li>
          ))}
        </ul>
      );
      listItems = [];
    }
  }

  for (let i = 0; i < lines.length; i++) {
    const line = lines[i].replace(/\r$/, "").trimEnd();

    // Horizontal rule
    if (/^-{3,}\s*$/.test(line.trim())) {
      flushList();
      elements.push(<hr key={key++} className="chat-divider" />);
      continue;
    }

    // H3: ### text
    const h3Match = line.match(/^###\s+\*?\*?(.+?)\*?\*?\s*$/);
    if (h3Match) {
      flushList();
      const title = h3Match[1].replace(/\*+/g, "").trim();
      elements.push(<h4 key={key++} className="chat-heading">{title}</h4>);
      continue;
    }

    // H2: ## text
    const h2Match = line.match(/^##\s+(.+)$/);
    if (h2Match) {
      flushList();
      elements.push(<h3 key={key++} className="chat-heading">{renderInline(h2Match[1])}</h3>);
      continue;
    }

    // Numbered list: 1. text
    const numberedMatch = line.match(/^\s*(\d+)\.\s+(.+)$/);
    if (numberedMatch) {
      flushList();
      elements.push(
        <div key={key++} className="chat-numbered">
          <span className="chat-num">{numberedMatch[1]}</span>
          <span>{renderInline(numberedMatch[2])}</span>
        </div>
      );
      continue;
    }

    // Bullet: - text
    const bulletMatch = line.match(/^\s*[-•]\s+(.+)$/);
    if (bulletMatch) {
      listItems.push(bulletMatch[1]);
      continue;
    }

    // Empty line
    if (line.trim() === "") {
      flushList();
      continue;
    }

    // Normal paragraph
    flushList();
    elements.push(<p key={key++} className="chat-para">{renderInline(line)}</p>);
  }
  flushList();

  return <div className="msg-content msg-formatted">{elements}</div>;
}

/* ── Avatar icons ── */
function UserAvatar() {
  return (
    <div className="msg-avatar msg-avatar-user">
      <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
        <path d="M20 21v-2a4 4 0 00-4-4H8a4 4 0 00-4 4v2" />
        <circle cx="12" cy="7" r="4" />
      </svg>
    </div>
  );
}

function TutorAvatar() {
  return (
    <div className="msg-avatar msg-avatar-tutor">
      <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
        <path d="M21 15a2 2 0 01-2 2H7l-4 4V5a2 2 0 012-2h14a2 2 0 012 2z" />
      </svg>
    </div>
  );
}

export default function ChatPage() {
  const { lecture, chatHistory, setChatHistory } = useLecture();
  const [draft, setDraft] = useState("");
  const [sending, setSending] = useState(false);
  const [error, setError] = useState(null);
  const scrollRef = useRef(null);

  useEffect(() => {
    scrollRef.current?.scrollTo({
      top: scrollRef.current.scrollHeight,
      behavior: "smooth",
    });
  }, [chatHistory, sending]);

  async function handleSend(e) {
    e?.preventDefault();
    const message = typeof e === "string" ? e : draft.trim();
    if (!message || sending) return;

    setDraft("");
    setError(null);
    setSending(true);

    // optimistic render of the user's message while waiting for the reply
    const optimisticHistory = [
      ...chatHistory,
      { role: "user", content: message },
    ];
    setChatHistory(optimisticHistory);

    try {
      const result = await sendChatMessage(lecture.id, message, chatHistory);
      setChatHistory(result.history);
    } catch (err) {
      setError(err.message || "Could not get an answer.");
      setChatHistory(chatHistory); // roll back the optimistic message
    } finally {
      setSending(false);
    }
  }

  function handleSuggestion(text) {
    setSending(true);
    setError(null);
    const optimisticHistory = [
      ...chatHistory,
      { role: "user", content: text },
    ];
    setChatHistory(optimisticHistory);

    sendChatMessage(lecture.id, text, chatHistory)
      .then((result) => setChatHistory(result.history))
      .catch((err) => {
        setError(err.message || "Could not get an answer.");
        setChatHistory(chatHistory);
      })
      .finally(() => {
        setSending(false);
        setDraft("");
      });
  }

  return (
    <section className="chat-section">
      <div className="chat-header-bar">
        <h2 className="section-title">
          <span className="title-number">04</span>
          Ask Question
        </h2>
        <div className="chat-status">
          <span className={`chat-status-dot ${sending ? "chat-status-active" : ""}`} />
          <span className="chat-status-text">
            {sending ? "Thinking…" : "Online"}
          </span>
        </div>
      </div>

      <div className="chat-container">
        <div className="chat-window" ref={scrollRef}>
          {chatHistory.length === 0 && (
            <div className="chat-empty">
              <div className="chat-empty-visual">
                <svg className="chat-empty-icon-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.2" strokeLinecap="round" strokeLinejoin="round">
                  <path d="M21 15a2 2 0 01-2 2H7l-4 4V5a2 2 0 012-2h14a2 2 0 012 2z" />
                  <line x1="9" y1="9" x2="15" y2="9" />
                  <line x1="9" y1="13" x2="13" y2="13" />
                </svg>
              </div>
              <h3 className="chat-empty-title">Ask Question</h3>
              <p className="chat-empty-desc">
                Your full lecture notes are loaded as context. Ask anything — explanations, quizzes, comparisons, or deep dives.
              </p>
              <div className="chat-empty-suggestions">
                {SUGGESTIONS.map((s) => (
                  <button
                    key={s.text}
                    className="chat-suggestion"
                    onClick={() => handleSuggestion(s.text)}
                  >
                    <span className="chat-suggestion-icon">{s.icon}</span>
                    {s.text}
                  </button>
                ))}
              </div>
            </div>
          )}

          {chatHistory.map((m, i) => (
            <div key={i} className={`msg-row msg-row-${m.role}`}>
              {m.role === "user" ? <UserAvatar /> : <TutorAvatar />}
              <div className={`msg msg-${m.role}`}>
                <span className="msg-role">
                  {m.role === "user" ? "You" : "Answer"}
                </span>
                <FormattedContent text={m.content} role={m.role} />
              </div>
            </div>
          ))}

          {sending && (
            <div className="msg-row msg-row-assistant">
              <TutorAvatar />
              <div className="msg msg-assistant">
                <span className="msg-role">Answer</span>
                <p className="msg-content msg-typing">
                  <span className="typing-dots">
                    <span className="typing-dot" />
                    <span className="typing-dot" />
                    <span className="typing-dot" />
                  </span>
                  thinking…
                </p>
              </div>
            </div>
          )}
        </div>
      </div>

      {error && <div className="error-box">{error}</div>}

      <form className="chat-input-row" onSubmit={handleSend}>
        <input
          className="chat-input"
          value={draft}
          onChange={(e) => setDraft(e.target.value)}
          placeholder="Type your question…"
          disabled={sending}
        />
        <button
          className="btn-send"
          type="submit"
          disabled={sending || !draft.trim()}
          aria-label="Send message"
        >
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round">
            <line x1="22" y1="2" x2="11" y2="13" />
            <polygon points="22 2 15 22 11 13 2 9 22 2" />
          </svg>
        </button>
      </form>
    </section>
  );
}
