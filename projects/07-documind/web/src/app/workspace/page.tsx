import type { Metadata } from "next";

import { Workspace } from "@/components/workspace";

export const metadata: Metadata = {
  title: "Workspace — DocuMind",
  description:
    "Upload documents, inspect how they were indexed, and rebuild the local index.",
};

export default function WorkspacePage() {
  return <Workspace />;
}
