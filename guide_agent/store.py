"""Vector DB: Chroma, persisted on disk, with cosine distance.

Two collections:
- mkdocs_user_guide: text chunks, nomic-embed-text vectors (768 dims)
- mkdocs_images:     screenshots, CLIP vectors (512 dims)   <- bonus 1

Chroma returns a cosine *distance* (0 = same direction). We show similarity = 1 - distance.
"""
import re
from functools import lru_cache
from pathlib import Path

import chromadb
from langchain_chroma import Chroma

from . import config
from .embeddings import clip, text_embeddings

COSINE = {"hnsw:space": "cosine"}
IMAGE_EXT = {".png", ".jpg", ".jpeg", ".gif", ".webp"}


@lru_cache
def client():
    return chromadb.PersistentClient(path=str(config.CHROMA_DIR))


# ---------- text ----------

def text_store():
    return Chroma(
        client=client(),
        collection_name=config.TEXT_COLLECTION,
        embedding_function=text_embeddings(),
        collection_metadata=COSINE,
    )


def build_text_store(chunks):
    try:
        client().delete_collection(config.TEXT_COLLECTION)
    except Exception:
        pass
    store = text_store()
    ids = [f"{d.metadata['source']}::{i}" for i, d in enumerate(chunks)]
    store.add_documents(chunks, ids=ids)
    return store


MKDOCS_WORDS = re.compile(r"\bmkdocs(\.ya?ml)?\b", re.IGNORECASE)


def clean_query(query: str) -> str:
    """Drop "mkdocs" / "mkdocs.yml" from a search query.

    Every chunk is about MkDocs, so the word carries no information, but it pulls results toward
    chunks that repeat it (the theme *named* "mkdocs"). Models add it to almost every query:
    "copyright mkdocs.yml" missed the copyright section entirely, "copyright" ranks it first.
    """
    cleaned = " ".join(MKDOCS_WORDS.sub(" ", query).split())
    return cleaned if len(cleaned) >= 3 else query


def search_text(query: str, k: int = config.TOP_K):
    """Return [(Document, similarity)] best first."""
    hits = text_store().similarity_search_with_score(clean_query(query), k=k)
    return [(doc, 1 - dist) for doc, dist in hits]


# ---------- images (bonus 1) ----------

def find_image_refs(docs_dir: Path = config.DOCS_DIR):
    """Which pages use each image, and with what alt text. Stored as metadata."""
    refs = {}
    pattern = re.compile(r"!\[([^\]]*)\]\(([^)]+)\)|<img[^>]*src=\"([^\"]+)\"[^>]*alt=\"([^\"]*)\"")
    for page in docs_dir.rglob("*.md"):
        for m in pattern.finditer(page.read_text(encoding="utf-8")):
            alt, src = (m.group(1), m.group(2)) if m.group(2) else (m.group(4), m.group(3))
            ref = refs.setdefault(Path(src).name, {"alts": set(), "pages": set()})
            if alt:
                ref["alts"].add(alt)
            ref["pages"].add(page.relative_to(docs_dir).as_posix())
    return refs


def image_collection():
    return client().get_or_create_collection(config.IMAGE_COLLECTION, metadata=COSINE)


def build_image_store(img_dir: Path = config.IMG_DIR):
    try:
        client().delete_collection(config.IMAGE_COLLECTION)
    except Exception:
        pass
    paths = sorted(p for p in img_dir.iterdir() if p.suffix.lower() in IMAGE_EXT)
    refs = find_image_refs()
    metadatas = []
    for p in paths:
        ref = refs.get(p.name, {"alts": set(), "pages": set()})
        metadatas.append({
            "path": p.relative_to(config.MKDOCS_REPO).as_posix(),   # same on Windows and Linux
            "alt": "; ".join(sorted(ref["alts"])) or p.stem.replace("-", " ").replace("_", " "),
            "pages": ", ".join(sorted(ref["pages"])) or "not referenced",
        })
    collection = image_collection()
    collection.add(ids=[p.name for p in paths], embeddings=clip().embed_images(paths), metadatas=metadatas)
    return len(paths)


def images_available() -> bool:
    try:
        return client().get_collection(config.IMAGE_COLLECTION).count() > 0
    except Exception:
        return False


def search_images(query: str, k: int = 2, min_score: float = config.IMAGE_MIN_SCORE):
    """Text -> CLIP text vector -> nearest screenshots. Return [(metadata, similarity)]."""
    if not images_available():
        return []
    res = image_collection().query(query_embeddings=[clip().embed_text(query)], n_results=k)
    hits = [(meta, 1 - dist) for meta, dist in zip(res["metadatas"][0], res["distances"][0])]
    return [(m, s) for m, s in hits if s >= min_score]
