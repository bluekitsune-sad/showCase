import type { Metadata } from "next";

import "./globals.css";

export const metadata: Metadata = {
  title: "DocuMind — ask the document",
  description:
    "Local-first document reading: upload a PDF or text file, ask questions, and get answers with citations.",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
