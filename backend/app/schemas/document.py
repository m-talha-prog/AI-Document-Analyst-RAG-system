from datetime import datetime
from pydantic import BaseModel
class DocumentOut(BaseModel):
    id: str; name: str; filename: str; size_bytes: int; pages: int; chunks: int; status: str; error: str | None = None; uploaded_at: datetime
    model_config = {"from_attributes": True}
class ChatRequest(BaseModel):
    question: str
    document_ids: list[str] = []
    conversation_id: str | None = None
class Source(BaseModel):
    document_id: str; document_name: str; page_number: int; score: float
class ChatResponse(BaseModel):
    conversation_id: str; answer: str; sources: list[Source]; retrieval: dict
