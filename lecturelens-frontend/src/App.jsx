import { useState } from "react";
import { LectureProvider, useLecture } from "./context/LectureContext";
import Header from "./components/Header";
import Tabs from "./components/Tabs";
import UploadPage from "./pages/UploadPage";
import SummaryPage from "./pages/SummaryPage";
import FlashcardsPage from "./pages/FlashcardsPage";
import ChatPage from "./pages/ChatPage";

const TABS = [
  { id: "upload", label: "Upload", number: "01" },
  { id: "summary", label: "Summary", number: "02" },
  { id: "flashcards", label: "Flashcards", number: "03" },
  { id: "tutor", label: "Ask Question", number: "04" },
];

function Shell() {
  const [activeTab, setActiveTab] = useState("upload");
  const { lecture } = useLecture();
  const locked = !lecture;

  function renderPage() {
    switch (activeTab) {
      case "upload":
        return <UploadPage onDone={() => setActiveTab("summary")} />;
      case "summary":
        return <SummaryPage />;
      case "flashcards":
        return <FlashcardsPage />;
      case "tutor":
        return <ChatPage />;
      default:
        return null;
    }
  }

  return (
    <div className={`shell ${activeTab === "tutor" ? "shell-wide" : ""}`}>
      <Header />
      <Tabs tabs={TABS} active={activeTab} onChange={setActiveTab} locked={locked} />
      <main className="page">{renderPage()}</main>
    </div>
  );
}

export default function App() {
  return (
    <LectureProvider>
      <Shell />
    </LectureProvider>
  );
}
