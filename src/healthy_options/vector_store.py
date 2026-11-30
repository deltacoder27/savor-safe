"""Zero-cost retrieval: lightweight local keyword ranking (no network)."""
import re
from collections import Counter


def _terms(text: str) -> Counter:
    return Counter(re.findall(r"[a-z0-9]+", text.lower()))


class LocalRetriever:
    def __init__(self, chunks: list[str]):
        self.chunks = chunks

    def retrieve(self, query: str, top_k: int = 6) -> list[str]:
        q = _terms(query)
        ranked = sorted(enumerate(self.chunks), key=lambda pair: (sum((q & _terms(pair[1])).values()), -pair[0]), reverse=True)
        selected = [chunk for _, chunk in ranked[:top_k] if sum((q & _terms(chunk)).values()) > 0]
        return selected or self.chunks[:top_k]
