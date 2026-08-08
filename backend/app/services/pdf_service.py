import re
import fitz
from dataclasses import dataclass

@dataclass
class PageText:
    page_number: int
    text: str
    section: str | None = None

def clean_text(text: str) -> str:
    text = text.replace("\u00a0", " ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()

def extract_pdf(path: str) -> list[PageText]:
    pages: list[PageText] = []
    with fitz.open(path) as doc:
        for i, page in enumerate(doc):
            text = clean_text(page.get_text("text"))
            if text:
                pages.append(PageText(i + 1, text, detect_section(text)))
    return pages

def detect_section(text: str) -> str | None:
    for line in text.splitlines()[:12]:
        candidate = line.strip()
        if 3 <= len(candidate) <= 120 and not candidate.endswith((".", ",", ";")):
            if len(candidate.split()) <= 12:
                return candidate
    return None
