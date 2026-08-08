from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import get_settings
from app.api.documents import router as documents_router
from app.api.chat import router as chat_router
from app.api.health import router as health_router

settings = get_settings()
app = FastAPI(title="AI Document Analyst API", version="1.0.0", description="Transparent RAG document intelligence API")
app.add_middleware(CORSMiddleware, allow_origins=[x.strip() for x in settings.cors_origins.split(",")], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
app.include_router(documents_router); app.include_router(chat_router); app.include_router(health_router)
@app.get("/")
def root(): return {"name": "AI Document Analyst", "status": "running"}
