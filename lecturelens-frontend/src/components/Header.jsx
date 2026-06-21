import { useLecture } from "../context/LectureContext";

export default function Header() {
  const { lecture, reset } = useLecture();

  return (
    <header className="header">
      <div className="header-brand">
        <div className="header-logo">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round">
            <circle cx="12" cy="12" r="10" />
            <line x1="12" y1="8" x2="12" y2="12" />
            <line x1="12" y1="16" x2="12.01" y2="16" />
            <path d="M9.5 9.5c0-1.38 1.12-2.5 2.5-2.5s2.5 1.12 2.5 2.5c0 1.03-.63 1.92-1.5 2.3V14" />
          </svg>
        </div>
        <div>
          <h1 className="wordmark">LectureLens</h1>
          <p className="tagline">slides → study material, instantly</p>
        </div>
      </div>

      {lecture && (
        <div className="header-meta">
          <span className="header-filename" title={lecture.filename}>
            {lecture.filename}
          </span>
          <button className="btn-text" onClick={reset}>
            ↻ Start over
          </button>
        </div>
      )}
    </header>
  );
}
