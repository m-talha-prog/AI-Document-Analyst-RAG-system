from app.services.rag_service import build_context

def test_context_has_explicit_sources():
    text = build_context([{"document_name":"report.pdf","page_number":7,"section":"Finance","text":"Revenue was 10M."}])
    assert "SOURCE 1" in text
    assert "Page: 7" in text
    assert "Revenue was 10M." in text
