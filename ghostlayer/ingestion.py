import requests
from bs4 import BeautifulSoup
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pypdf import PdfReader
from docx import Document as DocxDoc
from config import CHUNK_SIZE, CHUNK_OVERLAP
from persona_data import PERSONA_TEXTS

_splitter = RecursiveCharacterTextSplitter(
    chunk_size=CHUNK_SIZE,
    chunk_overlap=CHUNK_OVERLAP
)

# ── Loaders ────────────────────────────────────────────────────────

def _load_pdf(path: str) -> str:
    reader = PdfReader(path)
    return "\n".join(page.extract_text() or "" for page in reader.pages)

def _load_docx(path: str) -> str:
    return "\n".join(p.text for p in DocxDoc(path).paragraphs)

def _load_txt(path: str) -> str:
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read()

def _load_url(url: str) -> str:
    try:
        r = requests.get(url, timeout=10, headers={"User-Agent": "Mozilla/5.0"})
        r.raise_for_status()
        soup = BeautifulSoup(r.text, "html.parser")
        for tag in soup(["script", "style", "nav", "footer", "header"]):
            tag.decompose()
        return " ".join(soup.get_text(separator=" ").split())
    except Exception as e:
        print(f"⚠️  URL failed ({url}): {e}")
        return ""

# ── Core ingestion ─────────────────────────────────────────────────

def ingest_all(
    extra_files: list[str] = [],
    extra_urls:  list[str] = []
) -> tuple[list[str], list[dict]]:

    all_chunks: list[str]  = []
    all_metas:  list[dict] = []

    # 1. Persona core data (from persona_data.py)
    for entry in PERSONA_TEXTS:
        text = entry["text"].strip()
        meta = {
            "source":   entry.get("source",   "persona_core"),
            "category": entry.get("category", "general"),
            "type":     "persona_core",
        }
        if len(text) <= 300:
            # Keep short quotes intact — never split opinions mid-sentence
            all_chunks.append(text)
            all_metas.append(meta)
        else:
            for sub in _splitter.split_text(text):
                all_chunks.append(sub)
                all_metas.append(meta)

    print(f"📝 Persona core: {len(all_chunks)} chunks")

    # 2. Extra uploaded files
    for path in extra_files:
        try:
            ext = path.rsplit(".", 1)[-1].lower()
            raw = (_load_pdf(path)  if ext == "pdf"  else
                   _load_docx(path) if ext == "docx" else
                   _load_txt(path))
            for sub in _splitter.split_text(raw):
                all_chunks.append(sub)
                all_metas.append({"source": path, "category": "general", "type": "uploaded_file"})
            print(f"📎 File loaded: {path}")
        except Exception as e:
            print(f"⚠️  Skipping file {path}: {e}")

    # 3. Extra URLs
    for url in extra_urls:
        raw = _load_url(url)
        if raw:
            for sub in _splitter.split_text(raw):
                all_chunks.append(sub)
                all_metas.append({"source": url, "category": "general", "type": "url"})
            print(f"🔗 URL loaded: {url}")

    print(f"✅ Total chunks ready: {len(all_chunks)}")
    return all_chunks, all_metas
