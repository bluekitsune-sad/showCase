"""Text extraction, page-aware chunking and deterministic local embeddings."""

from __future__ import annotations

import hashlib
import math
import re
from dataclasses import dataclass
from io import BytesIO
from pathlib import Path

from pypdf import PdfReader
from pypdf.errors import PdfReadError


class IngestionError(ValueError):
    """A file could not be turned into readable text."""


class UnsupportedFileType(IngestionError):
    """The uploaded file is not a type this service accepts."""


class EmptyDocument(IngestionError):
    """The file contains no extractable text."""


PDF_MAGIC = b"%PDF"
PDF_EXTENSIONS = {".pdf"}
TEXT_EXTENSIONS = {".txt", ".md", ".markdown", ".text"}


@dataclass(frozen=True)
class ExtractedDocument:
    pages: list[str]
    page_count: int


@dataclass(frozen=True)
class Chunk:
    page: int
    text: str


def extract_document(filename: str, content_type: str, data: bytes) -> ExtractedDocument:
    if not data:
        raise EmptyDocument("The uploaded file is empty.")

    extension = Path(filename or "").suffix.lower()
    media_type = (content_type or "").lower()

    if extension in PDF_EXTENSIONS or media_type == "application/pdf" or data.startswith(PDF_MAGIC):
        if not data.startswith(PDF_MAGIC):
            raise IngestionError("The file is not a valid PDF.")
        return _extract_pdf(data)

    if extension in TEXT_EXTENSIONS or media_type.startswith("text/"):
        return _extract_text(data)

    raise UnsupportedFileType("Only PDF, TXT and Markdown files are supported.")


def _extract_pdf(data: bytes) -> ExtractedDocument:
    try:
        reader = PdfReader(BytesIO(data))
    except (PdfReadError, ValueError) as exc:
        raise IngestionError("The PDF could not be read.") from exc

    pages = [(page.extract_text() or "").strip() for page in reader.pages]
    if not any(pages):
        raise EmptyDocument("No extractable text found. Scanned PDFs are not supported.")
    return ExtractedDocument(pages=pages, page_count=len(pages))


def _extract_text(data: bytes) -> ExtractedDocument:
    try:
        decoded = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        decoded = data.decode("latin-1")

    normalized = decoded.replace("\r\n", "\n").replace("\r", "\n")
    pages = [segment.strip() for segment in normalized.split("\f")]
    pages = [page for page in pages if page]
    if not pages:
        raise EmptyDocument("The file has no readable text.")
    return ExtractedDocument(pages=pages, page_count=len(pages))


def chunk_pages(pages: list[str], chunk_size: int = 900, overlap: int = 150) -> list[Chunk]:
    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")
    overlap = max(0, min(overlap, chunk_size - 1))

    chunks: list[Chunk] = []
    for page_number, raw in enumerate(pages, start=1):
        text = raw.replace("\r\n", "\n").replace("\r", "\n")
        paragraphs = [part.strip() for part in re.split(r"\n\s*\n", text) if part.strip()]
        if not paragraphs:
            continue

        buffer = ""
        for paragraph in paragraphs:
            if len(paragraph) > chunk_size:
                if buffer:
                    chunks.append(Chunk(page_number, buffer))
                    buffer = ""
                chunks.extend(Chunk(page_number, piece) for piece in _windows(paragraph, chunk_size, overlap))
                continue

            candidate = f"{buffer}\n\n{paragraph}" if buffer else paragraph
            if len(candidate) <= chunk_size:
                buffer = candidate
                continue

            if buffer:
                chunks.append(Chunk(page_number, buffer))
                tail = _tail(buffer, overlap)
                candidate = f"{tail}\n\n{paragraph}".strip() if tail else paragraph
                if len(candidate) > chunk_size:
                    chunks.extend(Chunk(page_number, piece) for piece in _windows(candidate, chunk_size, overlap))
                    buffer = ""
                else:
                    buffer = candidate
            else:
                chunks.extend(Chunk(page_number, piece) for piece in _windows(paragraph, chunk_size, overlap))
                buffer = ""

        if buffer:
            chunks.append(Chunk(page_number, buffer))

    return [chunk for chunk in chunks if chunk.text.strip()]


def _windows(text: str, size: int, overlap: int) -> list[str]:
    pieces: list[str] = []
    start = 0
    length = len(text)
    while start < length:
        end = min(start + size, length)
        piece = text[start:end].strip()
        if piece:
            pieces.append(piece)
        if end >= length:
            break
        start = max(end - overlap, start + 1)
    return pieces


def _tail(text: str, overlap: int) -> str:
    if overlap <= 0:
        return ""
    tail = text[-overlap:]
    space = tail.find(" ")
    if space != -1:
        tail = tail[space + 1 :]
    return tail.strip()


_TOKEN_RE = re.compile(r"[a-z0-9]+")


def embed_text(text: str, dim: int = 256) -> list[float]:
    vector = [0.0] * dim
    tokens = _TOKEN_RE.findall(text.lower())
    if not tokens:
        return vector

    features = tokens + [f"{first} {second}" for first, second in zip(tokens, tokens[1:], strict=False)]
    for feature in features:
        digest = hashlib.blake2b(feature.encode("utf-8"), digest_size=8).digest()
        value = int.from_bytes(digest, "big")
        index = value % dim
        sign = 1.0 if (value >> 11) & 1 else -1.0
        vector[index] += sign

    norm = math.sqrt(sum(component * component for component in vector))
    if norm == 0:
        return vector
    return [round(component / norm, 6) for component in vector]


def cosine_similarity(left: list[float], right: list[float]) -> float:
    return sum(a * b for a, b in zip(left, right, strict=False))


SAMPLE_DOCUMENTS: list[dict[str, object]] = [
    {
        "filename": "retrieval-augmented-reading.txt",
        "content_type": "text/plain",
        "pages": [
            (
                "Retrieval-Augmented Reading: A Field Study\n\n"
                "Abstract. Readers forget most of a long report within a week. This study follows "
                "twelve researchers who read the same ninety-page market report twice: once "
                "linearly, once with a retrieval tool that returned the exact passage behind every "
                "answer. Recall after seven days was 41 percent higher in the retrieval condition, "
                "and participants reported more confidence in claims they could check.\n\n"
                "1. Introduction. The problem is not access to information but the cost of "
                "verifying it. A summary that cannot point to its source asks the reader to trust a "
                "black box. We therefore measure not only answer accuracy but also the time it takes "
                "to confirm an answer against the original document."
            ),
            (
                "2. Method. Each participant received the report in PDF form and a short list of "
                "factual questions. The control group answered from memory and a full-text search "
                "box. The treatment group used a prototype that indexed paragraphs, retrieved the "
                "closest passages, and quoted them beside each answer. Every quote included a page "
                "number and a highlighted span.\n\n"
                "3. Results. Treatment participants found a supporting passage in a median of 19 "
                "seconds, against 74 seconds for the control group. The largest gain came from "
                "questions whose wording did not match the document, where keyword search failed "
                "but semantic retrieval surfaced the right paragraph."
            ),
            (
                "4. Discussion. Citations change behaviour: readers check more claims when checking "
                "is cheap. The prototype was deliberately conservative and refused to answer when no "
                "passage scored above a threshold, which participants preferred to a fluent guess.\n\n"
                "5. Limitations. The sample is small, the report is a single domain, and the "
                "prototype ran on a laptop with a local index. We did not test scanned documents, and "
                "the study says nothing about long-term retention beyond one week."
            ),
        ],
    },
    {
        "filename": "master-services-agreement.txt",
        "content_type": "text/plain",
        "pages": [
            (
                "Master Services Agreement\n\n"
                "This agreement is made between Northwind Studio and the client named in the "
                "accompanying order form. It covers design and engineering services delivered on a "
                "fixed-scope basis. The order form controls the fees, the delivery dates and the "
                "named contacts.\n\n"
                "1. Services. The studio will provide the services described in each statement of "
                "work with reasonable skill and care. Anything not described in a statement of work "
                "is out of scope until both parties agree a written change."
            ),
            (
                "2. Payment. Invoices are issued monthly and are payable within thirty days. Late "
                "amounts may carry interest at one percent per month. The client may withhold payment "
                "only for a genuine dispute raised in writing before the due date.\n\n"
                "3. Intellectual property. On full payment the client owns the deliverables created "
                "specifically for it. The studio retains ownership of its pre-existing tools, "
                "libraries and know-how, and grants the client a perpetual licence to use them as "
                "embedded in the deliverables."
            ),
            (
                "4. Confidentiality. Each party will protect the other's confidential information "
                "and use it only to perform this agreement. The obligation does not cover information "
                "that is public, independently developed, or required to be disclosed by law.\n\n"
                "5. Termination. Either party may terminate for material breach after fifteen days' "
                "written notice if the breach is not cured. On termination the client pays for work "
                "performed and accepted up to that date."
            ),
        ],
    },
    {
        "filename": "aster-desk-lamp-manual.txt",
        "content_type": "text/plain",
        "pages": [
            (
                "Aster Desk Lamp — Product Manual\n\n"
                "Thank you for choosing the Aster desk lamp. Please read this manual before "
                "assembly. The lamp is rated for indoor use only and ships with a 1.8 metre braided "
                "cable, a weighted base, and a dimmable warm-white LED module.\n\n"
                "Box contents: lamp head, upright arm, weighted base, power adapter, and this manual. "
                "If any part is missing, contact support before assembly."
            ),
            (
                "Assembly. Place the weighted base on a flat surface. Screw the upright arm into the "
                "base until it is finger-tight, then attach the lamp head to the arm and tighten the "
                "collar. Route the cable through the clip at the back of the arm so it does not pull "
                "on the joint.\n\n"
                "Operation. Press the touch button once to switch on, again to cycle brightness, and "
                "hold to dim. The lamp remembers the last brightness when switched off at the button. "
                "Unplug the adapter before cleaning."
            ),
            (
                "Care and safety. Clean the lamp with a dry or slightly damp cloth. Do not use "
                "solvents. Keep the adapter away from water and do not cover the lamp head, because "
                "the LED module needs airflow. If the cable is damaged, stop using the lamp and order "
                "a replacement adapter from the manufacturer.\n\n"
                "Warranty. The lamp is covered for two years against manufacturing defects. The "
                "warranty does not cover accidental damage, water ingress, or use with a non-approved "
                "adapter."
            ),
        ],
    },
]
