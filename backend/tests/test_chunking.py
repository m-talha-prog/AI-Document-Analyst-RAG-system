from app.services.chunking_service import Chunker
from app.services.pdf_service import PageText

def test_chunking_preserves_page_metadata():
    pages = [PageText(3, "Paragraph one.\n\nParagraph two.\n\nParagraph three.", "Methods")]
    chunks = Chunker(size_words=3, overlap_words=1).chunk_pages(pages)
    assert chunks
    assert all(c.page_number == 3 for c in chunks)
    assert all(c.section == "Methods" for c in chunks)
