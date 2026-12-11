export const apiUrl = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export type ChunkSummary = {
  id: string;
  index: number;
  page: number;
  char_count: number;
  preview: string;
};

export type DocumentSummary = {
  id: string;
  filename: string;
  content_type: string;
  size_bytes: number;
  pages: number;
  char_count: number;
  status: string;
  chunk_count: number;
  created_at: string;
  updated_at: string;
};

export type DocumentDetail = DocumentSummary & {
  chunks: ChunkSummary[];
};

export type Citation = {
  index: number;
  chunk_id: string;
  document_id: string;
  document_name: string;
  page: number;
  quote: string;
  score: number;
};

export type Message = {
  id: string;
  role: "user" | "assistant";
  content: string;
  citations: Citation[];
  created_at: string;
};

export type ConversationSummary = {
  id: string;
  title: string;
  document_ids: string[];
  message_count: number;
  created_at: string;
  updated_at: string;
};

export type ConversationDetail = ConversationSummary & {
  messages: Message[];
};

export type Flashcard = {
  id: string;
  question: string;
  answer: string;
  page: number;
};

export type StudySet = {
  document_id: string;
  document_name: string;
  summary: string;
  key_points: string[];
  notes: string;
  flashcards: Flashcard[];
  created_at: string;
  updated_at: string;
};

export class ApiError extends Error {
  status: number;

  constructor(message: string, status: number) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

function detailFromBody(body: unknown): string | null {
  if (body && typeof body === "object" && "detail" in body) {
    const detail = (body as { detail?: unknown }).detail;
    if (typeof detail === "string" && detail.trim()) {
      return detail;
    }
  }
  return null;
}

async function readError(response: Response): Promise<string> {
  let body: unknown = null;
  try {
    body = await response.json();
  } catch {
    body = null;
  }
  return detailFromBody(body) ?? `The API returned ${response.status} ${response.statusText}.`;
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let response: Response;
  try {
    response = await fetch(`${apiUrl}${path}`, init);
  } catch {
    throw new ApiError("Could not reach the local API. Start it with `make api`, then try again.", 0);
  }
  if (!response.ok) {
    throw new ApiError(await readError(response), response.status);
  }
  if (response.status === 204) {
    return undefined as T;
  }
  return (await response.json()) as T;
}

export function listDocuments(): Promise<DocumentSummary[]> {
  return request<DocumentSummary[]>("/documents");
}

export function getDocument(documentId: string): Promise<DocumentDetail> {
  return request<DocumentDetail>(`/documents/${documentId}`);
}

export function deleteDocument(documentId: string): Promise<void> {
  return request<void>(`/documents/${documentId}`, { method: "DELETE" });
}

export function reindexDocument(documentId: string): Promise<DocumentDetail> {
  return request<DocumentDetail>(`/documents/${documentId}/reindex`, { method: "POST" });
}

export function listConversations(): Promise<ConversationSummary[]> {
  return request<ConversationSummary[]>("/conversations");
}

export function getConversation(conversationId: string): Promise<ConversationDetail> {
  return request<ConversationDetail>(`/conversations/${conversationId}`);
}

export function deleteConversation(conversationId: string): Promise<void> {
  return request<void>(`/conversations/${conversationId}`, { method: "DELETE" });
}

export function askQuestion(
  question: string,
  documentIds: string[],
  conversationId: string | null,
): Promise<ConversationDetail> {
  return request<ConversationDetail>("/conversations", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      question,
      document_ids: documentIds,
      conversation_id: conversationId,
    }),
  });
}

export function getStudySet(documentId: string): Promise<StudySet> {
  return request<StudySet>(`/documents/${documentId}/study`);
}

export function generateStudySet(documentId: string): Promise<StudySet> {
  return request<StudySet>(`/documents/${documentId}/study`, { method: "POST" });
}

export function studyExportUrl(documentId: string): string {
  return `${apiUrl}/documents/${documentId}/study/export`;
}

export function uploadDocument(
  file: File,
  onProgress: (percent: number) => void,
): Promise<DocumentDetail> {
  return new Promise((resolve, reject) => {
    const request_ = new XMLHttpRequest();
    request_.open("POST", `${apiUrl}/documents`);
    request_.responseType = "json";
    request_.upload.onprogress = (event) => {
      if (event.lengthComputable && event.total > 0) {
        onProgress(Math.round((event.loaded / event.total) * 100));
      }
    };
    request_.onload = () => {
      const body = request_.response;
      if (request_.status >= 200 && request_.status < 300) {
        onProgress(100);
        resolve(body as DocumentDetail);
        return;
      }
      reject(
        new ApiError(
          detailFromBody(body) ?? `The upload failed with status ${request_.status}.`,
          request_.status,
        ),
      );
    };
    request_.onerror = () => {
      reject(new ApiError("Could not reach the local API. Start it with `make api`, then try again.", 0));
    };
    const form = new FormData();
    form.append("file", file);
    request_.send(form);
  });
}

export function formatBytes(bytes: number): string {
  if (bytes < 1024) {
    return `${bytes} B`;
  }
  const units = ["KB", "MB", "GB"];
  let value = bytes / 1024;
  let unit = units[0];
  for (let index = 1; index < units.length && value >= 1024; index += 1) {
    value /= 1024;
    unit = units[index];
  }
  return `${value.toFixed(value >= 10 ? 0 : 1)} ${unit}`;
}

export function formatDate(iso: string): string {
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) {
    return iso;
  }
  return date.toLocaleString(undefined, {
    day: "numeric",
    month: "short",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

export function contentLabel(contentType: string): string {
  if (contentType === "application/pdf") {
    return "PDF";
  }
  if (contentType.includes("markdown")) {
    return "Markdown";
  }
  if (contentType.startsWith("text/")) {
    return "Text";
  }
  return contentType || "File";
}
