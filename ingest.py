"""Build the vector DB: load -> clean -> chunk -> embed -> store.

    python ingest.py               # text + images
    python ingest.py --no-images   # text only (skip CLIP)
"""
import argparse
import json

from guide_agent import config
from guide_agent.chunking import load_chunks
from guide_agent.store import build_image_store, build_text_store


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-images", action="store_true", help="skip the CLIP image index (bonus 1)")
    args = parser.parse_args()

    if not config.USER_GUIDE_DIR.exists():
        raise SystemExit(f"{config.USER_GUIDE_DIR} not found. Run: git clone --depth 1 https://github.com/mkdocs/mkdocs.git")

    chunks = load_chunks()
    sizes = [len(c.page_content) for c in chunks]
    print(f"{len(chunks)} chunks | chars min {min(sizes)}, avg {sum(sizes) // len(sizes)}, max {max(sizes)}")

    config.ROOT.joinpath("outputs").mkdir(exist_ok=True)
    with open(config.ROOT / "outputs" / "chunks.jsonl", "w", encoding="utf-8") as f:
        for c in chunks:
            f.write(json.dumps({"text": c.page_content, **c.metadata}, ensure_ascii=False) + "\n")
    print("Saved outputs/chunks.jsonl")

    print(f"Embedding text with {config.EMBED_MODEL} into Chroma ({config.CHROMA_DIR}) ...")
    build_text_store(chunks)
    print("Text collection ready.")

    if not args.no_images:
        try:
            print(f"Embedding images from {config.IMG_DIR} with {config.CLIP_MODEL} ...")
            print(f"Image collection ready: {build_image_store()} images.")
        except ImportError:
            print("sentence-transformers not installed: skipping images. pip install sentence-transformers")


if __name__ == "__main__":
    main()
