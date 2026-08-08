from fastapi import APIRouter
from app.core.config import get_settings
router = APIRouter(prefix="/api/health", tags=["health"])
@router.get("")
def health():
    s = get_settings()
    return {"status": "ok", "gemini_configured": bool(s.gemini_api_key), "embedding_model": s.embedding_model}
