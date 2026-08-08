from google import genai
from google.genai import types
from app.core.config import get_settings

SYSTEM_PROMPT = """You are an AI Document Analyst. Answer ONLY from the supplied retrieved document context.
Rules:
1. Never invent facts, figures, names, dates, or citations.
2. Do not use outside knowledge unless the user explicitly asks for it and the application enables it.
3. If the retrieved context does not support the answer, say you could not find the information in the uploaded documents.
4. Distinguish document facts from reasonable interpretation.
5. Cite factual claims using [Source N] markers matching the supplied sources.
6. If sources conflict, explicitly describe the conflict and cite both.
7. Be concise but useful.
8. Never claim a source contains information that is absent.
"""

def generate_answer(question: str, context: str, history: list[dict] | None = None) -> str:
    settings = get_settings()
    if not settings.gemini_api_key:
        raise RuntimeError("Gemini API key is not configured. Add GEMINI_API_KEY to backend/.env.")
    client = genai.Client(api_key=settings.gemini_api_key)
    history_text = "\n".join(f"{m['role'].upper()}: {m['content']}" for m in (history or [])[-6:])
    prompt = f"{SYSTEM_PROMPT}\n\nCONVERSATION HISTORY:\n{history_text}\n\nRETRIEVED DOCUMENT CONTEXT:\n{context}\n\nUSER QUESTION:\n{question}\n\nANSWER:"
    response = client.models.generate_content(
        model=settings.gemini_model,
        contents=prompt,
        config=types.GenerateContentConfig(temperature=0.1, max_output_tokens=1200),
    )
    return response.text or "I couldn't generate an answer from the retrieved document context."
