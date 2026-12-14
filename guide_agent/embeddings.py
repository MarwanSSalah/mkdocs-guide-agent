"""Embedding models.

Text: nomic-embed-text through Ollama (or, on the cloud backend, the same model through
fastembed). It was trained with task prefixes, so documents
get "search_document: " and queries get "search_query: ". Without them retrieval is worse.

Images (bonus 1): CLIP. Images and text go into the same vector space, so a text query
like "dark mode toggle" can find a screenshot.
"""
from functools import lru_cache

import numpy as np
from langchain_core.embeddings import Embeddings
from langchain_ollama import OllamaEmbeddings

from . import config


class NomicEmbeddings(OllamaEmbeddings):
    def embed_documents(self, texts):
        return super().embed_documents([f"search_document: {t}" for t in texts])

    def embed_query(self, text):
        return super().embed_query(f"search_query: {text}")


class LocalNomicEmbeddings(Embeddings):
    """Cloud backend: the same nomic-embed-text v1.5 model, run in-process with fastembed (ONNX).

    fastembed rather than sentence-transformers: nomic's custom model code doesn't load with
    transformers 5. fastembed adds no task prefixes itself, so we add them like Ollama's version.
    """

    def __init__(self, model_name: str = config.EMBED_MODEL):
        from fastembed import TextEmbedding
        self.model = TextEmbedding(model_name)

    def _encode(self, texts):
        vectors = np.asarray(list(self.model.embed(texts, batch_size=16)))
        return (vectors / np.linalg.norm(vectors, axis=1, keepdims=True)).tolist()

    def embed_documents(self, texts):
        return self._encode([f"search_document: {t}" for t in texts])

    def embed_query(self, text):
        return self._encode([f"search_query: {text}"])[0]


@lru_cache
def text_embeddings():
    if config.CLOUD:
        return LocalNomicEmbeddings()
    return NomicEmbeddings(model=config.EMBED_MODEL, base_url=config.OLLAMA_URL)


class ClipEmbedder:
    """CLIP ViT-B/32 through sentence-transformers (downloads ~600 MB on first use)."""

    def __init__(self, model_name: str = config.CLIP_MODEL):
        from sentence_transformers import SentenceTransformer   # heavy import, only when needed
        self.model = SentenceTransformer(model_name)

    def embed_images(self, paths):
        from PIL import Image
        images = [Image.open(p).convert("RGB") for p in paths]
        return np.asarray(self.model.encode(images, normalize_embeddings=True)).tolist()

    def embed_text(self, text: str):
        return np.asarray(self.model.encode([text], normalize_embeddings=True))[0].tolist()


@lru_cache
def clip():
    return ClipEmbedder()
