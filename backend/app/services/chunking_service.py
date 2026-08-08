from dataclasses import dataclass
from app.services.pdf_service import PageText

@dataclass
class ChunkData:
    page_number: int
    text: str
    section: str | None

class Chunker:
    def __init__(self, size_words: int = 900, overlap_words: int = 150):
        if overlap_words >= size_words:
            raise ValueError("overlap_words must be smaller than size_words")
        self.size = size_words
        self.overlap = overlap_words

    def chunk_pages(self, pages: list[PageText]) -> list[ChunkData]:
        chunks: list[ChunkData] = []
        for page in pages:
            paragraphs = [p.strip() for p in page.text.split("\n\n") if p.strip()]
            current: list[str] = []
            count = 0
            for paragraph in paragraphs:
                words = paragraph.split()
                if count and count + len(words) > self.size:
                    chunks.append(ChunkData(page.page_number, " ".join(current), page.section))
                    tail = " ".join(current).split()[-self.overlap:]
                    current = tail
                    count = len(tail)
                current.extend(words)
                count += len(words)
            if current:
                chunks.append(ChunkData(page.page_number, " ".join(current), page.section))
        return chunks
