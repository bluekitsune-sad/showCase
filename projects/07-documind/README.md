# DocuMind

**Category:** 4 — I have an AI idea
**Built for:** Students, researchers, freelancers and anyone drowning in PDFs
**Label:** For individuals & customers
**Status:** In progress
**Folder:** `projects/07-documind`
**Stack:** Python 3.11 · FastAPI · Next.js · TypeScript · local embeddings (RAG)

## The problem

A 90-page report takes an afternoon to read and a week to forget. Chatbots answer from general knowledge, not from the document in front of you, and they do not show where an answer came from. People need answers they can check.

## What it does

- Drop in a PDF or text file and get a structured summary with the document's own structure preserved.
- Ask a question and get an answer with inline citations that jump to the exact passage.
- Turn the document into notes and flashcards, then export them.

## Scope

**In scope for v1**

- Upload with type/size validation and text extraction
- Chunking with overlap, local embeddings, SQLite-backed index
- Cited Q&A over one document or a selection of documents
- Summary, key-information extraction, notes and flashcards
- Conversation history per document
- Deterministic mock LLM by default; real provider behind an env flag

**Out of scope for v1 (documented, not hidden)**

- OCR for scanned images
- Multi-user accounts and sharing
- Fine-tuning or model hosting
- Audio transcription

## Data model

`Document` (filename, pages, status), `Chunk` (text, page, embedding), `Conversation`, `Message` (role, content, citations), `Note`, `Flashcard`, `Job`.

Seed: three sample documents (a research paper, a contract, a product manual) already indexed so the demo works on first load.

## What is built so far

The service split and the reading-first shell are in place. The API exposes a typed settings object and a `/health` endpoint that reports its version, environment, embedding model and mock-mode status. The web app renders the product front page and checks that API on load, so a missing backend is visible instead of failing silently. Upload, extraction, indexing and cited answers are the next increments; this page does not pretend they already exist.

## Run it locally

Requires Python 3.11+ and Node.js 20+.

```bash
cd api
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp ../.env.example ../api/.env
cd ..

cd web
npm install
cp ../.env.example .env.local
cd ..
```

Start the two halves in separate terminals from this folder:

```bash
make api    # http://127.0.0.1:8000 — docs at /docs
make web    # http://localhost:3000
```

`make api` uses the Python on your `PATH`, so activate the virtual environment in that terminal first. The API and web apps both run without a key; the model provider defaults to the deterministic mock.

## Screenshots

The scaffold opens on a reading-first landing page: a serif headline, a live API status chip, and a worked citation that shows what an answer with a source will look like. Below it, three steps describe the retrieval path. The page is responsive from 360 px and the status chip explains how to start the API if it is down.

## How it works (short architecture note)

Two processes, one repository. `api/` is a FastAPI service with Pydantic settings; `web/` is a Next.js App Router front end that talks to it over `NEXT_PUBLIC_API_URL`. The planned retrieval pipeline is paragraph-aware chunking, local embeddings stored beside the source text in SQLite, cosine retrieval over the closest chunks, and an answer provider that must attach a page-plus-passage citation to every claim. The provider interface has a deterministic mock as its default so the demo needs no key and no spend.

## What I left out, and why

- **OCR.** Scanned documents need an image pipeline and a model; text PDFs cover the useful demo without adding that weight.
- **Accounts and sharing.** The product is local-first, so a single workspace is the honest default rather than a login screen that protects nothing.
- **Real model hosting.** The answer quality story is the citations, not a particular vendor; the provider interface keeps that choice open.
- **Audio transcription.** It is a different ingestion problem and would blur the document focus.

## License

MIT
