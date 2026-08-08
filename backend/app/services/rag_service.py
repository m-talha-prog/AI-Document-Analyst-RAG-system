from app.core.config import get_settings
from app.services.embedding_service import embed_texts
from app.services.vector_store import vector_store
from app.services.llm_service import generate_answer


def build_context(results: list[dict]) -> str:
    blocks = []
    for i, item in enumerate(results, 1):
        blocks.append(
            f"SOURCE {i}\nDocument: {item['document_name']}\nPage: {item['page_number']}\n"
            f"Section: {item.get('section') or 'Not specified'}\nText: {item['text']}"
        )
    return "\n\n".join(blocks)

def answer_question(question: str, document_ids: set[str] | None, history: list[dict] | None = None):
    settings = get_settings()
    qvec = embed_texts([question])
    results = vector_store.search(qvec, settings.top_k, document_ids)
    results = [r for r in results if r["score"] >= settings.relevance_threshold]
    if not results:
        return {
            "answer": "I couldn't find information relevant enough to answer that question in the selected uploaded documents.",
            "sources": [],
            "retrieval": {"count": 0, "threshold": settings.relevance_threshold},
        }
    context = build_context(results)
    answer = generate_answer(question, context, history)
    sources = [
        {"document_id": r["document_id"], "document_name": r["document_name"], "page_number": r["page_number"], "score": round(r["score"], 4)}
        for r in results
    ]
    return {"answer": answer, "sources": sources, "retrieval": {"count": len(results), "threshold": settings.relevance_threshold}}
