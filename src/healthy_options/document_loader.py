from pathlib import Path
import re
import zipfile
import xml.etree.ElementTree as ET


SUPPORTED = {".txt", ".docx", ".pdf"}


def load_document(path: str | Path) -> tuple[str, dict]:
    path = Path(path)
    suffix = path.suffix.lower()
    if suffix not in SUPPORTED:
        raise ValueError(f"Unsupported document type: {suffix or '(none)'}")
    if suffix == ".txt":
        text = path.read_text(encoding="utf-8", errors="replace")
    elif suffix == ".docx":
        with zipfile.ZipFile(path) as archive:
            xml = ET.fromstring(archive.read("word/document.xml"))
        ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
        text = "\n".join("".join(node.itertext()) for node in xml.findall(".//w:p", ns))
    else:
        try:
            import fitz
        except ImportError as exc:
            raise RuntimeError("PDF support requires the free PyMuPDF package. Install requirements.txt.") from exc
        with fitz.open(path) as pdf:
            text = "\n".join(page.get_text() for page in pdf)
    text = re.sub(r"[ \t]+", " ", text).strip()
    if not text:
        raise ValueError("The document contains no readable text.")
    return text, {"filename": path.name, "format": suffix[1:], "characters": len(text)}
