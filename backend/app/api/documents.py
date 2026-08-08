from pathlib import Path
from uuid import uuid4
import shutil
from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks, Depends
from sqlalchemy.orm import Session
from app.core.config import get_settings
from app.models.db import get_db, Document, Chunk
from app.schemas.document import DocumentOut
from app.services.pdf_service import extract_pdf
from app.services.chunking_service import Chunker
from app.services.embedding_service import embed_texts
from app.services.vector_store import vector_store

router = APIRouter(prefix="/api/documents", tags=["documents"])
ROOT = Path(__file__).resolve().parents[2] / "data" / "documents"
ROOT.mkdir(parents=True, exist_ok=True)

def process_document(doc_id: str, path: Path):
    from app.models.db import SessionLocal
    db = SessionLocal()
    doc = db.get(Document, doc_id)
    try:
        doc.status = "Processing"; db.commit()
        pages = extract_pdf(str(path))
        if not pages:
            raise ValueError("No selectable text was found. This may be a scanned or image-only PDF.")
        settings = get_settings()
        chunks = Chunker(settings.chunk_size_words, settings.chunk_overlap_words).chunk_pages(pages)
        texts = [c.text for c in chunks]
        doc.status = "Embedding"; doc.pages = len(pages); db.commit()
        vectors = embed_texts(texts)
        metadata = []
        for c in chunks:
            cid = uuid4().hex
            metadata.append({"chunk_id": cid, "document_id": doc_id, "document_name": doc.name, "page_number": c.page_number, "section": c.section, "text": c.text})
            db.add(Chunk(id=cid, document_id=doc_id, page_number=c.page_number, text=c.text, section=c.section))
        vector_store.add(vectors, metadata)
        doc.chunks = len(chunks); doc.status = "Ready"; db.commit()
    except Exception as exc:
        doc.status = "Failed"; doc.error = str(exc); db.commit()
    finally:
        db.close()

@router.post("/upload", response_model=DocumentOut)
async def upload_document(background_tasks: BackgroundTasks, file: UploadFile = File(...), db: Session = Depends(get_db)):
    settings = get_settings()
    if file.content_type != "application/pdf":
        raise HTTPException(400, "Only PDF files are supported.")
    data = await file.read()
    if len(data) > settings.max_file_size_mb * 1024 * 1024:
        raise HTTPException(413, f"PDF exceeds the {settings.max_file_size_mb} MB limit.")
    doc_id = uuid4().hex
    safe_name = Path(file.filename or "document.pdf").name
    path = ROOT / f"{doc_id}.pdf"
    path.write_bytes(data)
    doc = Document(id=doc_id, name=safe_name, filename=safe_name, size_bytes=len(data), status="Uploading")
    db.add(doc); db.commit(); db.refresh(doc)
    background_tasks.add_task(process_document, doc_id, path)
    return doc

@router.get("", response_model=list[DocumentOut])
def list_documents(db: Session = Depends(get_db)):
    return db.query(Document).order_by(Document.uploaded_at.desc()).all()

@router.get("/{doc_id}", response_model=DocumentOut)
def get_document(doc_id: str, db: Session = Depends(get_db)):
    doc = db.get(Document, doc_id)
    if not doc: raise HTTPException(404, "Document not found.")
    return doc

@router.delete("/{doc_id}")
def delete_document(doc_id: str, db: Session = Depends(get_db)):
    doc = db.get(Document, doc_id)
    if not doc: raise HTTPException(404, "Document not found.")
    db.query(Chunk).filter(Chunk.document_id == doc_id).delete()
    db.delete(doc); db.commit()
    vector_store.remove_document(doc_id)
    path = ROOT / f"{doc_id}.pdf"
    if path.exists(): path.unlink()
    return {"ok": True}

@router.get("/{doc_id}/pages/{page}")
def document_page(doc_id: str, page: int):
    path = ROOT / f"{doc_id}.pdf"
    if not path.exists(): raise HTTPException(404, "Document file not found.")
    return {"url": f"/api/documents/{doc_id}/file#page={page}"}

@router.get("/{doc_id}/file")
def document_file(doc_id: str):
    from fastapi.responses import FileResponse
    path = ROOT / f"{doc_id}.pdf"
    if not path.exists(): raise HTTPException(404, "Document file not found.")
    return FileResponse(path, media_type="application/pdf")
