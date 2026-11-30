import re


def chunk_text(text: str, size: int = 900, overlap: int = 150) -> list[str]:
    if size <= overlap or overlap < 0:
        raise ValueError("chunk size must be greater than nonnegative overlap")
    sentences = re.split(r"(?<=[.!?])\s+|\n+", text.strip())
    chunks: list[str] = []
    current = ""
    for sentence in sentences:
        if not sentence:
            continue
        if len(current) + len(sentence) + 1 > size and current:
            chunks.append(current.strip())
            current = current[-overlap:] if overlap else ""
        current += (" " if current else "") + sentence
    if current.strip():
        chunks.append(current.strip())
    return chunks
