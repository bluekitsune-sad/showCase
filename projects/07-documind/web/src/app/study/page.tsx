import type { Metadata } from "next";

import { Study } from "@/components/study";

export const metadata: Metadata = {
  title: "Study — DocuMind",
  description:
    "Turn an indexed document into a summary, key points, notes and flashcards, then export it as Markdown.",
};

export default function StudyPage() {
  return <Study />;
}
