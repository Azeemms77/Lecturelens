import { useEffect, useState, useMemo } from "react";
import { getSummary } from "../api";
import { useLecture } from "../context/LectureContext";

/* ── Lightweight Markdown-to-JSX renderer ── */
function renderInline(text) {
  // Handle bold **text** and *italic*
  const parts = [];
  let remaining = text;
  let key = 0;

  while (remaining.length > 0) {
    // Bold: **text**
    const boldMatch = remaining.match(/\*\*(.+?)\*\*/);
    if (boldMatch) {
      const before = remaining.slice(0, boldMatch.index);
      if (before) parts.push(<span key={key++}>{before}</span>);
      parts.push(<strong key={key++} className="summary-bold">{boldMatch[1]}</strong>);
      remaining = remaining.slice(boldMatch.index + boldMatch[0].length);
      continue;
    }

    // Italic: *text*
    const italicMatch = remaining.match(/\*(.+?)\*/);
    if (italicMatch) {
      const before = remaining.slice(0, italicMatch.index);
      if (before) parts.push(<span key={key++}>{before}</span>);
      parts.push(<em key={key++} className="summary-italic">{italicMatch[1]}</em>);
      remaining = remaining.slice(italicMatch.index + italicMatch[0].length);
      continue;
    }

    // No more matches
    parts.push(<span key={key++}>{remaining}</span>);
    break;
  }

  return parts;
}

function MarkdownSummary({ text }) {
  const lines = text.split("\n");
  const elements = [];
  let key = 0;
  let inList = false;
  let listItems = [];

  function flushList() {
    if (listItems.length > 0) {
      elements.push(
        <ul key={key++} className="summary-list">
          {listItems.map((item, i) => (
            <li key={i} className="summary-list-item">{renderInline(item)}</li>
          ))}
        </ul>
      );
      listItems = [];
      inList = false;
    }
  }

  for (let i = 0; i < lines.length; i++) {
    const line = lines[i].replace(/\r$/, "").trimEnd();

    // Skip horizontal rules
    if (/^-{3,}\s*$/.test(line.trim())) {
      flushList();
      elements.push(<hr key={key++} className="summary-divider" />);
      continue;
    }

    // H3: ### **text**
    const h3Match = line.match(/^###\s+\*?\*?(.+?)\*?\*?\s*$/);
    if (h3Match) {
      flushList();
      const title = h3Match[1].replace(/\*+/g, "").trim();
      elements.push(
        <h3 key={key++} className="summary-section-title">{title}</h3>
      );
      continue;
    }

    // H2: ## text
    const h2Match = line.match(/^##\s+(.+)$/);
    if (h2Match) {
      flushList();
      elements.push(
        <h2 key={key++} className="summary-heading">{renderInline(h2Match[1])}</h2>
      );
      continue;
    }

    // Numbered list: 1. **text**
    const numberedMatch = line.match(/^\s*(\d+)\.\s+(.+)$/);
    if (numberedMatch) {
      flushList();
      elements.push(
        <div key={key++} className="summary-numbered-item">
          <span className="summary-number">{numberedMatch[1]}.</span>
          <p className="summary-numbered-text">{renderInline(numberedMatch[2])}</p>
        </div>
      );
      continue;
    }

    // Bullet list: - text
    const bulletMatch = line.match(/^\s*[-•]\s+(.+)$/);
    if (bulletMatch) {
      inList = true;
      listItems.push(bulletMatch[1]);
      continue;
    }

    // Empty line
    if (line.trim() === "") {
      flushList();
      continue;
    }

    // Regular paragraph
    flushList();
    elements.push(
      <p key={key++} className="summary-paragraph">{renderInline(line)}</p>
    );
  }

  flushList();
  return <>{elements}</>;
}

export default function SummaryPage() {
  const { lecture, setLecture } = useLecture();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (!lecture || lecture.summary) return;
    fetchSummary();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [lecture?.id]);

  async function fetchSummary() {
    setLoading(true);
    setError(null);
    try {
      const result = await getSummary(lecture.id);
      setLecture({ ...lecture, summary: result.summary });
    } catch (err) {
      setError(err.message || "Couldn't generate a summary.");
    } finally {
      setLoading(false);
    }
  }

  if (loading) {
    return (
      <section>
        <h2 className="section-title">
          <span className="title-number">02</span>
          Summary
        </h2>
        <div className="summary-loading">
          <div className="summary-loading-shimmer" />
          <div className="summary-loading-shimmer short" />
          <div className="summary-loading-shimmer" />
          <div className="summary-loading-shimmer medium" />
          <div className="summary-loading-shimmer short" />
          <p className="loading-line">
            <span className="spinner" aria-hidden="true" /> Generating your study notes…
          </p>
        </div>
      </section>
    );
  }

  if (error) {
    return (
      <section>
        <h2 className="section-title">
          <span className="title-number">02</span>
          Summary
        </h2>
        <div className="error-box">{error}</div>
        <button className="btn-secondary" onClick={fetchSummary}>
          Try again
        </button>
      </section>
    );
  }

  if (!lecture?.summary) return null;

  return (
    <section>
      <h2 className="section-title">
        <span className="title-number">02</span>
        Summary
      </h2>

      <div className="summary-notes">
        <div className="summary-notes-inner">
          <MarkdownSummary text={lecture.summary} />
        </div>
      </div>
    </section>
  );
}
