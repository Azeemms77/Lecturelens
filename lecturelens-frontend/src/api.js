const BASE_URL = "http://127.0.0.1:8000";

async function handleResponse(res) {
  if (!res.ok) {
    let detail = res.statusText;
    try {
      const data = await res.json();
      detail = data.detail || JSON.stringify(data);
    } catch {
      // body wasn't JSON, fall back to statusText
    }
    throw new Error(typeof detail === "string" ? detail : JSON.stringify(detail));
  }
  return res.json();
}

export async function uploadLecture(file) {
  const formData = new FormData();
  formData.append("file", file);
  const res = await fetch(`${BASE_URL}/upload`, {
    method: "POST",
    body: formData,
  });
  return handleResponse(res);
}

export async function getLecture(lectureId) {
  const res = await fetch(`${BASE_URL}/lectures/${lectureId}`);
  return handleResponse(res);
}

export async function getSummary(lectureId) {
  const res = await fetch(`${BASE_URL}/summary/${lectureId}`, { method: "POST" });
  return handleResponse(res);
}

export async function getFlashcards(lectureId) {
  const res = await fetch(`${BASE_URL}/flashcards/${lectureId}`, { method: "POST" });
  return handleResponse(res);
}

export async function sendChatMessage(lectureId, message, history) {
  const res = await fetch(`${BASE_URL}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ lecture_id: lectureId, message, history }),
  });
  return handleResponse(res);
}
