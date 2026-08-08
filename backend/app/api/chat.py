from uuid import uuid4
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.models.db import get_db, Conversation, Message, Document
from app.schemas.document import ChatRequest, ChatResponse
from app.services.rag_service import answer_question

router = APIRouter(prefix="/api/chat", tags=["chat"])

@router.post("", response_model=ChatResponse)
def chat(req: ChatRequest, db: Session = Depends(get_db)):
    if not req.question.strip(): raise HTTPException(400, "Question cannot be empty.")
    ids = set(req.document_ids)
    if ids:
        found = {d.id for d in db.query(Document).filter(Document.id.in_(ids)).all()}
        ids &= found
    if req.conversation_id:
        conv = db.get(Conversation, req.conversation_id)
        if not conv: raise HTTPException(404, "Conversation not found.")
    else:
        conv = Conversation(id=uuid4().hex, title=req.question[:80])
        db.add(conv); db.commit()
    history = [{"role": m.role, "content": m.content} for m in db.query(Message).filter(Message.conversation_id == conv.id).order_by(Message.created_at).all()]
    result = answer_question(req.question, ids or None, history)
    db.add(Message(id=uuid4().hex, conversation_id=conv.id, role="user", content=req.question))
    db.add(Message(id=uuid4().hex, conversation_id=conv.id, role="assistant", content=result["answer"]))
    db.commit()
    return {"conversation_id": conv.id, **result}

@router.get("/conversations")
def conversations(db: Session = Depends(get_db)):
    return [{"id": c.id, "title": c.title, "created_at": c.created_at} for c in db.query(Conversation).order_by(Conversation.created_at.desc()).all()]

@router.get("/conversations/{conversation_id}")
def conversation(conversation_id: str, db: Session = Depends(get_db)):
    c = db.get(Conversation, conversation_id)
    if not c: raise HTTPException(404, "Conversation not found.")
    return {"id": c.id, "title": c.title, "messages": [{"role": m.role, "content": m.content} for m in db.query(Message).filter(Message.conversation_id == c.id).order_by(Message.created_at).all()]}

@router.delete("/conversations/{conversation_id}")
def delete_conversation(conversation_id: str, db: Session = Depends(get_db)):
    c = db.get(Conversation, conversation_id)
    if not c: raise HTTPException(404, "Conversation not found.")
    db.query(Message).filter(Message.conversation_id == c.id).delete(); db.delete(c); db.commit()
    return {"ok": True}
