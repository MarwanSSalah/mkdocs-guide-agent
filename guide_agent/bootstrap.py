"""First-run setup for hosts with no build step (Streamlit Community Cloud).

Downloads the MkDocs docs if they're missing and builds the vector DB if it's empty.
Locally you do the same with `git clone` + `python ingest.py`.
"""
import io
import shutil
import tempfile
import urllib.request
import zipfile
from pathlib import Path

from . import config
from .chunking import load_chunks
from .store import build_image_store, build_text_store, client

MKDOCS_ZIP = "https://codeload.github.com/mkdocs/mkdocs/zip/refs/heads/master"


def download_mkdocs(dest: Path = config.MKDOCS_REPO):
    """Same files as `git clone --depth 1`, without needing git."""
    with urllib.request.urlopen(MKDOCS_ZIP, timeout=60) as r:
        data = r.read()
    with tempfile.TemporaryDirectory() as tmp, zipfile.ZipFile(io.BytesIO(data)) as z:
        z.extractall(tmp)
        top = next(Path(tmp).iterdir())   # mkdocs-master/
        shutil.move(str(top), str(dest))


def text_count() -> int:
    try:
        return client().get_collection(config.TEXT_COLLECTION).count()
    except Exception:
        return 0


def ensure_index(images: bool = True, log=print):
    if not config.USER_GUIDE_DIR.exists():
        log("Downloading the MkDocs docs ...")
        download_mkdocs()
    if text_count() == 0:
        log(f"Embedding the user guide with {config.EMBED_MODEL} ...")
        build_text_store(load_chunks())
        if images:
            log(f"Embedding screenshots with {config.CLIP_MODEL} ...")
            build_image_store()
