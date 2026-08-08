# AI Document Analyst

> Ask questions. Find answers. Understand your documents.

A production-oriented AI Document Analyst built around a transparent **Retrieval-Augmented Generation (RAG)** pipeline.

Instead of simply uploading a PDF to an LLM, this project implements the complete retrieval pipeline:

**PDF → Extraction → Cleaning → Chunking → Embeddings → FAISS → Semantic Search → Retrieval → Context → Gemini → Grounded Answer → Source Citations**

The goal is to demonstrate practical AI engineering, RAG architecture, semantic retrieval, document processing, hallucination reduction, and full-stack application development.

---

## Features

### Document Intelligence

- PDF upload and validation
- Page-by-page text extraction using PyMuPDF
- Text cleaning
- Intelligent paragraph/sentence-aware chunking
- Configurable chunk size and overlap
- Page and document metadata preservation
- Local embedding generation
- FAISS vector indexing
- Semantic similarity search

### Grounded AI

- Gemini-powered question answering
- Retrieval-first RAG architecture
- Configurable retrieval `top_k`
- Relevance threshold filtering
- Context construction from retrieved chunks
- Grounded system prompt
- Explicit handling of unsupported questions
- Source and page citations
- Multi-document question answering

### Document Management

- Document library
- Multiple PDF support
- Document selection
- Upload status
- Page count
- Chunk count
- File size
- Upload date
- Document deletion

### Chat

- Persistent conversations
- Markdown responses
- Source citations
- Loading states
- Clear conversation
- Regenerate responses
- Copy answers
- Context-aware document questioning

### Document Viewer

- PDF preview
- Page navigation
- Page-level source references
- Citation-to-page navigation

### Engineering

- FastAPI REST API
- React + TypeScript frontend
- SQLite metadata storage
- FAISS vector search
- Local embeddings
- Pydantic validation
- Environment-based configuration
- CORS configuration
- Error handling
- Structured logging
- Unit tests
- Integration-oriented architecture

---

# Architecture

```text
                         ┌──────────────────────┐
                         │       React UI       │
                         │  TypeScript + Vite   │
                         └──────────┬───────────┘
                                    │
                                    │ REST API
                                    ▼
                         ┌──────────────────────┐
                         │       FastAPI        │
                         │       Backend        │
                         └──────────┬───────────┘
                                    │
                     ┌──────────────┴──────────────┐
                     │                             │
                     ▼                             ▼
              Document Ingestion              Chat / Query
                     │                             │
                     ▼                             ▼
               PDF Extraction               Query Embedding
                  PyMuPDF                         │
                     │                             ▼
                     ▼                          FAISS
              Text Cleaning                        │
                     │                             ▼
                     ▼                    Relevant Chunks
                Chunking                          │
                     │                             ▼
                     ▼                    Relevance Filtering
              Local Embeddings                     │
                     │                             ▼
                     ▼                    Context Construction
                   FAISS                           │
                     │                             ▼
                     └──────────────────────► Gemini API
                                                   │
                                                   ▼
                                         Grounded Answer
                                                   │
                                                   ▼
                                             Citations