import type { Metadata } from "next";

import { Ask } from "@/components/ask";

export const metadata: Metadata = {
  title: "Ask — DocuMind",
  description:
    "Ask questions about indexed documents and open the exact passage behind every answer.",
};

export default function AskPage() {
  return <Ask />;
}
