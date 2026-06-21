import { useRef, useState } from "react";
import { uploadLecture } from "../api";
import { useLecture } from "../context/LectureContext";

export default function UploadPage({ onDone }) {
  const { setLecture } = useLecture();
  const [file, setFile] = useState(null);
  const [dragActive, setDragActive] = useState(false);
  const [status, setStatus] = useState("idle"); // idle | uploading | error
  const [error, setError] = useState(null);
  const inputRef = useRef(null);

  function pickFile(selected) {
    if (!selected) return;
    if (!selected.name.toLowerCase().endsWith(".pdf")) {
      setError("Only PDF files are supported.");
      return;
    }
    setError(null);
    setFile(selected);
  }

  async function handleUpload() {
    if (!file) return;
    setStatus("uploading");
    setError(null);
    try {
      const lecture = await uploadLecture(file);
      if (lecture.status === "failed") {
        setError(lecture.error_message || "Extraction failed on the server.");
        setStatus("error");
        return;
      }
      setLecture(lecture);
      setStatus("idle");
      onDone?.();
    } catch (err) {
      setError(err.message || "Upload failed.");
      setStatus("error");
    }
  }

  return (
    <section>
      <h2 className="section-title">
        <span className="title-number">01</span>
        Upload your lecture
      </h2>
      <p className="section-hint">
        PDF only, for now. Image-heavy slide decks take longer — each slide
        without much text gets read by a vision model.
      </p>

      <div
        className={`dropzone ${dragActive ? "dropzone-active" : ""}`}
        onDragOver={(e) => {
          e.preventDefault();
          setDragActive(true);
        }}
        onDragLeave={() => setDragActive(false)}
        onDrop={(e) => {
          e.preventDefault();
          setDragActive(false);
          pickFile(e.dataTransfer.files?.[0]);
        }}
        onClick={() => inputRef.current?.click()}
        role="button"
        tabIndex={0}
      >
        <input
          ref={inputRef}
          type="file"
          accept="application/pdf"
          hidden
          onChange={(e) => pickFile(e.target.files?.[0])}
        />

        <svg className="dropzone-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
          <path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4" />
          <polyline points="17 8 12 3 7 8" />
          <line x1="12" y1="3" x2="12" y2="15" />
        </svg>

        {file ? (
          <p className="dropzone-filename">{file.name}</p>
        ) : (
          <>
            <p className="dropzone-main">
              Drop a PDF here, or click to browse
            </p>
            <p className="dropzone-sub">
              We'll extract text automatically
            </p>
          </>
        )}
      </div>

      {error && <div className="error-box">{error}</div>}

      <button
        className="btn-primary"
        onClick={handleUpload}
        disabled={!file || status === "uploading"}
      >
        {status === "uploading" ? (
          <>
            <span className="spinner" aria-hidden="true" />
            Reading slides…
          </>
        ) : (
          <>
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
              <polyline points="20 6 9 17 4 12" />
            </svg>
            Extract &amp; process
          </>
        )}
      </button>
    </section>
  );
}
