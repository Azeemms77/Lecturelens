import { useEffect, useState } from "react";
import { getFlashcards } from "../api";
import { useLecture } from "../context/LectureContext";

export default function FlashcardsPage() {
  const { lecture, setLecture } = useLecture();
  const [cards, setCards] = useState(null);
  const [index, setIndex] = useState(0);
  const [flipped, setFlipped] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (!lecture) return;
    if (lecture.flashcards_json) {
      setCards(JSON.parse(lecture.flashcards_json));
      return;
    }
    fetchCards();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [lecture?.id]);

  async function fetchCards() {
    setLoading(true);
    setError(null);
    try {
      const result = await getFlashcards(lecture.id);
      setCards(result.flashcards);
      setLecture({ ...lecture, flashcards_json: JSON.stringify(result.flashcards) });
    } catch (err) {
      setError(err.message || "Couldn't generate flashcards.");
    } finally {
      setLoading(false);
    }
  }

  function goTo(newIndex) {
    setFlipped(false);
    setIndex(newIndex);
  }

  function shuffle() {
    const shuffled = [...cards].sort(() => Math.random() - 0.5);
    setCards(shuffled);
    goTo(0);
  }

  if (loading) {
    return (
      <section>
        <h2 className="section-title">
          <span className="title-number">03</span>
          Flashcards
        </h2>
        <p className="loading-line">
          <span className="spinner" aria-hidden="true" /> Cutting your notes
          into flashcards…
        </p>
      </section>
    );
  }

  if (error) {
    return (
      <section>
        <h2 className="section-title">
          <span className="title-number">03</span>
          Flashcards
        </h2>
        <div className="error-box">{error}</div>
        <button className="btn-secondary" onClick={fetchCards}>
          Try again
        </button>
      </section>
    );
  }

  if (!cards || cards.length === 0) {
    return (
      <section>
        <h2 className="section-title">
          <span className="title-number">03</span>
          Flashcards
        </h2>
        <p className="section-hint">No flashcards came back for this lecture.</p>
        <button className="btn-secondary" onClick={fetchCards}>
          Try again
        </button>
      </section>
    );
  }

  const card = cards[index];
  const maxDots = Math.min(cards.length, 20); // limit dots for large decks

  return (
    <section>
      <div className="flashcards-head">
        <h2 className="section-title">
          <span className="title-number">03</span>
          Flashcards
        </h2>
        <span className="flashcards-count">
          {index + 1} / {cards.length}
        </span>
      </div>

      {/* Progress dots */}
      {cards.length <= maxDots && (
        <div className="flashcard-progress">
          {cards.map((_, i) => (
            <span
              key={i}
              className={`flashcard-dot ${i === index ? "flashcard-dot-active" : ""}`}
            />
          ))}
        </div>
      )}

      <div className="flashcard-stage">
        <div
          className={`flashcard ${flipped ? "flipped" : ""}`}
          onClick={() => setFlipped((f) => !f)}
          role="button"
          tabIndex={0}
          aria-label="Flip flashcard"
        >
          <div className="flashcard-inner">
            <div className="flashcard-face front">
              <span className="flashcard-eyebrow">Question</span>
              <p className="flashcard-text">{card.question}</p>
              <span className="flashcard-hint">
                <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                  <polyline points="17 1 21 5 17 9" />
                  <path d="M3 11V9a4 4 0 014-4h14" />
                  <polyline points="7 23 3 19 7 15" />
                  <path d="M21 13v2a4 4 0 01-4 4H3" />
                </svg>
                tap to flip
              </span>
            </div>
            <div className="flashcard-face back">
              <span className="flashcard-eyebrow">Answer</span>
              <p className="flashcard-text">{card.answer}</p>
            </div>
          </div>
        </div>
      </div>

      <div className="flashcard-controls">
        <button
          className="btn-secondary"
          onClick={() => goTo((index - 1 + cards.length) % cards.length)}
        >
          ← Prev
        </button>
        <button className="btn-text" onClick={shuffle}>
          ⇄ Shuffle
        </button>
        <button
          className="btn-secondary"
          onClick={() => goTo((index + 1) % cards.length)}
        >
          Next →
        </button>
      </div>
    </section>
  );
}
