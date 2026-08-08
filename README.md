# AI Document Analyst

A production-oriented document intelligence application built around a transparent Retrieval-Augmented Generation (RAG) pipeline.

## Architecture

```text
PDF
 ↓
PyMuPDF extraction
 ↓
Cleaning + page preservation
 ↓
Paragraph/sentence-aware chunking
 ↓
Local SentenceTransformer embeddings
 ↓
FAISS cosine/IP vector search
 ↓
Relevance threshold + top-k retrieval
 ↓
Structured source context
 ↓
Gemini 3.5 Flash
 ↓
Grounded answer + page citations
```

## Stack

- Frontend: React + TypeScript + Vite + CSS + React Markdown
- Backend: Python + FastAPI + Pydantic
- Extraction: PyMuPDF
- Embeddings: `sentence-transformers/all-MiniLM-L6-v2` locally
- Vector search: FAISS
- Metadata: SQLite + SQLAlchemy
- LLM: Google Gemini API via the modern `google-genai` SDK

## Run

### Backend

```bash
cd backend
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env   # Windows
# cp .env.example .env   # macOS/Linux
```

Add your Gemini API key to `.env`:

```env
GEMINI_API_KEY=your_key_here
```

Then:

```bash
python create_demo.py
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`.

## API

- `POST /api/documents/upload`
- `GET /api/documents`
- `GET /api/documents/{id}`
- `DELETE /api/documents/{id}`
- `GET /api/documents/{id}/file`
- `POST /api/chat`
- `GET /api/chat/conversations`
- `GET /api/chat/conversations/{id}`
- `DELETE /api/chat/conversations/{id}`
- `GET /api/health`

## RAG design decisions

### Why local embeddings?
Embedding generation stays local, reducing unnecessary API cost and keeping the document indexing path independent from the LLM provider.

### Why FAISS?
FAISS makes the vector retrieval layer explicit and easy to inspect for a portfolio project. The application stores chunk metadata separately so retrieved vectors can be mapped back to document/page sources.

### Why a relevance threshold?
Top-k retrieval alone can return weak matches. The threshold provides a second gate: if evidence is not sufficiently similar, the LLM is not called.

### Why no LangChain abstraction?
The core pipeline is intentionally implemented directly so the embedding, search, retrieval, context construction, prompt, and generation stages remain visible.

## Demo questions

- What was the company's revenue in 2025?
- What are the company's main products?
- What challenges did the company identify?
- Which page discusses the marketing strategy?
- What was the company's revenue in 2035? (should refuse because it is unsupported)

## Security

API keys stay on the backend. Uploaded filenames are sanitized, file size/type are validated, secrets are excluded from Git, and raw stack traces are not exposed to users.

## Testing

```bash
cd backend
pytest
```

## Future improvements

Hybrid search, reranking, OCR, table extraction, PostgreSQL, a cloud vector database, authentication, streaming responses, and a dedicated RAG evaluation framework.
