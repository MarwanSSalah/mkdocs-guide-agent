"""Heading-aware chunking for MkDocs pages.

1. Split each page at its `##` and `###` headings (never inside a code fence).
2. Prefix every chunk with its breadcrumb: "Configuration > Documentation layout > nav".
3. Merge tiny sections into the next one, split very long ones at paragraph breaks.
"""
import re
from pathlib import Path

from langchain_core.documents import Document

from . import config
from .cleaning import FENCE, clean_markdown, split_fenced

HEADING = re.compile(r"^(#{1,3})\s+(.*?)\s*(\{[^}]*\})?\s*#*\s*$")


def slugify(heading: str) -> str:
    """Same rule as MkDocs' default `toc` slugify, so links jump to the right section."""
    heading = re.sub(r"[*`]", "", heading).strip().lower()
    heading = re.sub(r"[^\w\s-]", "", heading)
    return re.sub(r"[\s]+", "-", heading)


def page_url(path: Path) -> str:
    return f"https://www.mkdocs.org/user-guide/{path.stem}/"


def split_sections(text: str):
    """Yield (h1, h2, h3, raw_section_text). Headings inside code fences are ignored."""
    h1 = h2 = h3 = ""
    lines, in_code = [], False
    for line in text.splitlines():
        if FENCE.match(line):
            in_code = not in_code
        m = None if in_code else HEADING.match(line)
        if m:
            level, title = len(m.group(1)), m.group(2).replace("*", "").strip()
            if level == 1:
                h1 = title
                continue
            if lines:
                yield h1, h2, h3, "\n".join(lines)
            lines = []
            if level == 2:
                h2, h3 = title, ""
            else:
                h3 = title
            continue
        lines.append(line)
    if lines:
        yield h1, h2, h3, "\n".join(lines)


def split_long(body: str, max_chars: int):
    """Split at blank lines, keeping code blocks whole. One paragraph of overlap."""
    paragraphs = []
    for is_code, block in split_fenced(body):
        paragraphs += [block] if is_code else [p for p in block.split("\n\n") if p.strip()]
    pieces, current = [], []
    for p in paragraphs:
        if current and len("\n\n".join(current + [p])) > max_chars:
            pieces.append("\n\n".join(current))
            last = current[-1]
            current = [last] if len(last) < max_chars // 3 else []   # small overlap for context
        current.append(p)
    if current:
        pieces.append("\n\n".join(current))
    return pieces


def chunk_page(path: Path, max_chars=config.MAX_CHUNK_CHARS, min_chars=config.MIN_CHUNK_CHARS):
    text = path.read_text(encoding="utf-8")
    sections = []
    for h1, h2, h3, raw in split_sections(text):
        body = clean_markdown(raw)
        if not body:
            continue
        crumbs = [c for c in (h1 or path.stem, h2, h3) if c]
        sections.append({"crumbs": crumbs, "anchor": slugify(h3 or h2) if (h3 or h2) else "", "body": body, "h2": h2})

    # merge sections that are too small to stand alone into the next one (page intro or same h2)
    merged = []
    for s in sections:
        prev = merged[-1] if merged else None
        if prev and len(prev["body"]) < min_chars and prev["h2"] in ("", s["h2"]):
            prev["body"] += f"\n\n{s['crumbs'][-1]}\n{s['body']}"
            continue
        merged.append(dict(s))

    docs = []
    for s in merged:
        breadcrumb = " > ".join(s["crumbs"])
        for i, piece in enumerate(split_long(s["body"], max_chars)):
            docs.append(Document(
                page_content=f"{breadcrumb}\n\n{piece}",
                metadata={
                    "source": f"user-guide/{path.name}",
                    "section": breadcrumb,
                    "url": page_url(path) + (f"#{s['anchor']}" if s["anchor"] else ""),
                    "part": i,
                },
            ))
    return docs


def load_chunks(user_guide_dir: Path = config.USER_GUIDE_DIR):
    docs = []
    for path in sorted(user_guide_dir.glob("*.md")):
        if path.name == "README.md":      # only a table of contents, no content
            continue
        docs += chunk_page(path)
    return docs
