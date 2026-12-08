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

The API ingests PDF, text and Markdown files with type and size checks, extracts text with `pypdf`, splits it into page-aware chunks with overlap, and stores a deterministic local embedding beside each chunk in SQLite. Uploaded documents, their chunk counts and a re-index endpoint live under `/documents`, and three synthetic sample documents are indexed on first start so the workspace has data to show. The Q&A layer adds cosine retrieval over the local index, an answer-provider interface whose default is a deterministic extractive mock, and conversation history in SQLite. The web app opens on a reading-first landing page and a `/workspace` surface: upload a file with live progress, see the library with page and chunk counts, inspect the extracted passages of a document, re-index it, or delete it. On `/ask` you choose all documents or a subset, ask a question, read an answer with inline citations, open the exact passage beside it, and return to past conversations. Empty, loading, offline and error states cover a fresh library, an empty history, or an API that is not running. The study surface at `/study` turns an indexed document into a summary, key information, structured notes and reveal-on-click flashcards, then exports the whole study set — summary, key points, notes and flashcards — as Markdown. Generation is deterministic and extractive: every line is drawn from the document's own sentences, so it works without a key and can be checked against the source. The API ships with a pytest suite covering every endpoint, a retrieval evaluation set, and a Dockerfile for running the service in isolation.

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

`make api` uses the Python on your `PATH`, so activate the virtual environment in that terminal first. The first start creates `api/documind.db` and seeds the three sample documents. The API and web apps both run without a key; the model provider defaults to the deterministic mock. To use an OpenAI-compatible provider instead, set `DOCUMIND_LLM_PROVIDER=openai` and `DOCUMIND_LLM_API_KEY` in `api/.env`.

### Run the API with Docker

The API folder has its own `Dockerfile`; the web app still runs with `make web`.

```bash
docker build -t documind-api ./api
docker run --rm -p 8000:8000 -v documind-data:/data documind-api
```

The container keeps its SQLite database on the `documind-data` volume and seeds the sample documents on first start. Point the web app at it with `NEXT_PUBLIC_API_URL=http://localhost:8000`. The image runs as a non-root user and exposes a `/health` healthcheck.

### Tests

```bash
cd api
pip install -r requirements-dev.txt
pytest       # endpoint, service and retrieval-evaluation tests
ruff check .
```

The suite covers every HTTP endpoint against a temporary database, the ingestion and study services, and a retrieval evaluation set in `api/tests/fixtures/retrieval_eval.json`. That file holds synthetic documents and questions where the answering document must be retrieved with its expected phrase, so a change to chunking or embeddings that degrades retrieval fails the suite instead of the interface.

## Screenshots

The scaffold opens on a reading-first landing page: a serif headline, a live API status chip, and a worked citation that shows what an answer with a source will look like. Below it, three steps describe the retrieval path. The page is responsive from 360 px and the status chip explains how to start the API if it is down.

The workspace at `/workspace` pairs an upload panel (drag or browse, with a byte-size readout and upload progress) with the document library and a per-document overview of pages, chunks, status and the first indexed passages. Re-indexing and deletion happen in place, and the library explains itself when it is empty or the API is offline.

The Q&A surface at `/ask` puts conversation history on the left, the conversation in the middle, and the selected source passage on the right. Numbered citations in an answer and the source chips below it both open the exact indexed passage with its document name and page, so a claim can be checked without leaving the page.

The study surface at `/study` lists the indexed documents, generates a study set for the selected one, and lays out the summary, key information, notes and flashcards in one scroll. Each flashcard reveals its answer on demand, a regenerate action refreshes the set in place, and the export button downloads the summary, key points, notes and flashcards as a Markdown file. A document without a study set shows a clear generate prompt instead of an empty panel.

## How it works (short architecture note)

```mermaid
flowchart LR
    Browser["Next.js web app"] -->|HTTP JSON| API["FastAPI service"]
    API --> Ingest["Ingestion and chunking"]
    Ingest --> Embed["Local hash embeddings"]
    Embed --> DB[("SQLite: documents, chunks, conversations, study sets")]
    API --> Retrieve["Cosine retrieval"]
    Retrieve --> DB
    Retrieve --> Provider["Answer provider: mock by default, OpenAI opt-in"]
    API --> Study["Study tools: summary, notes, flashcards"]
    Study --> DB
```

Two processes, one repository. `api/` is a FastAPI service with Pydantic settings; `web/` is a Next.js App Router front end that talks to it over `NEXT_PUBLIC_API_URL`. Uploads are validated by extension, media type and PDF magic bytes, then text is extracted page by page. Paragraph-aware chunking keeps page numbers for citations and carries a short overlap between chunks. Embeddings are a deterministic local hash vector (`local-hash-v1`), so the same text always yields the same vector with no model download or key. Retrieval is a cosine search over the closest chunks, scoped to all documents or a chosen subset. The answer-provider interface ships with a deterministic extractive mock that quotes the best-matching sentence and cites its passage, so the demo needs no key and no spend; setting `DOCUMIND_LLM_PROVIDER=openai` with a key switches to an OpenAI-compatible chat provider that is instructed to cite the same numbered passages. Conversations and messages are stored in SQLite with their citations, which is what makes history and source opening work after a reload.

## What I left out, and why

- **OCR.** Scanned documents need an image pipeline and a model; text PDFs cover the useful demo without adding that weight.
- **Accounts and sharing.** The product is local-first, so a single workspace is the honest default rather than a login screen that protects nothing.
- **Real model hosting.** The answer quality story is the citations, not a particular vendor; the provider interface keeps that choice open.
- **Audio transcription.** It is a different ingestion problem and would blur the document focus.

## License

MIT
