"""PDF -> clean text per page, then overlapping word chunks."""
import re

import pymupdf

CHUNK_SIZE = 150
OVERLAP = 30

# Running headers, footers and page numbers that are noise in every chunk
NOISE = re.compile(r"^(Reprint \d{4}-\d{2}|SCIENCE|SOUND|OUND|\d{1,3})$", re.I)
# The same phrase printed 3+ times in a row (how this PDF draws some bold text)
REPEAT = re.compile(r"(\S.{2,60}?)(?:\s*\1){2,}")


def clean(text: str) -> str:
    lines = []
    for line in (l.strip() for l in text.splitlines()):
        if not line or NOISE.match(line):
            continue
        line = REPEAT.sub(r"\1", line)
        if lines and line == lines[-1]:
            continue
        lines.append(line)
    return "\n".join(lines)


def extract_pages(file) -> list[str]:
    pages = []
    with pymupdf.open(file) as doc:
        for page in doc:
            middle = page.rect.width / 2
            # block type 0 means text
            blocks = [b for b in page.get_text("blocks") if b[6] == 0]
            # reading order: left column top to bottom, then right column
            blocks.sort(key=lambda b: (b[0] >= middle - 20, round(b[1]), b[0]))
            pages.append(clean("\n".join(b[4] for b in blocks)))

    if sum(len(p) for p in pages) < 200:
        raise ValueError("No readable text (is this a scanned PDF?).")
    return pages


def chunk_pages(pages: list[str], size: int = CHUNK_SIZE, overlap: int = OVERLAP) -> list[dict]:
    chunks = []
    step = size - overlap
    for page_number, text in enumerate(pages, start=1):
        words = text.split()
        for start in range(0, len(words), step):
            chunks.append({
                "id": len(chunks),
                "page": page_number,
                "text": " ".join(words[start:start + size]),
            })
            if start + size >= len(words):
                break
    return chunks