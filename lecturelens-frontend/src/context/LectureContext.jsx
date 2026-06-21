import { createContext, useContext, useState } from "react";

const LectureContext = createContext(null);

export function LectureProvider({ children }) {
  const [lecture, setLecture] = useState(null); // full record from GET/POST /upload, /lectures/{id}
  const [chatHistory, setChatHistory] = useState([]);

  function reset() {
    setLecture(null);
    setChatHistory([]);
  }

  return (
    <LectureContext.Provider
      value={{ lecture, setLecture, chatHistory, setChatHistory, reset }}
    >
      {children}
    </LectureContext.Provider>
  );
}

export function useLecture() {
  const ctx = useContext(LectureContext);
  if (!ctx) throw new Error("useLecture must be used inside a LectureProvider");
  return ctx;
}
