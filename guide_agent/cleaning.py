"""Clean MkDocs Markdown before embedding.

Rule: remove markup that adds noise to the vector, keep everything a user needs in the answer.
Code blocks are kept exactly as they are (they hold the YAML examples people ask for).
"""
import re

FENCE = re.compile(r"^\s*(```|~~~)")


def split_fenced(text: str):
    """Yield (is_code, block) pieces so we never touch the inside of a code fence."""
    block, in_code = [], False
    for line in text.splitlines():
        if FENCE.match(line):
            if not in_code:
                if block:
                    yield False, "\n".join(block)
                block, in_code = [line], True
            else:
                block.append(line)
                yield True, "\n".join(block)
                block, in_code = [], False
            continue
        block.append(line)
    if block:
        yield in_code, "\n".join(block)


def _clean_prose(text: str) -> str:
    # 1. Reference-style link definitions:  [name]: https://...   -> drop the line
    text = re.sub(r"^\s*\[[^\]]+\]:\s*\S+.*$", "", text, flags=re.M)
    # 2. mkdocstrings / mkdocs-click directives (":::" blocks) and their indented options
    text = re.sub(r"^:::.*(\n[ \t]+:.*)*", "", text, flags=re.M)
    # 3. Images: handled by the image index (bonus 1). Keep the alt text so the chunk
    #    still says a screenshot is there.
    text = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"(screenshot: \1)", text)
    text = re.sub(r"<img[^>]*alt=\"([^\"]*)\"[^>]*>", r"(screenshot: \1)", text)
    # 4. Links: keep the text, drop the URL.  [text](url) and [text][ref] -> text
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"\[([^\]]+)\]\[[^\]]*\]", r"\1", text)
    text = re.sub(r"\[([^\]\[]+)\](?![(\[:])", r"\1", text)    # shortcut refs: [Meta-Data]
    text = re.sub(r"<(https?://[^>]+)>", r"\1", text)          # autolinks
    # 5. Admonitions:  !!! note "Title"  /  ??? warning  -> "Note: Title"
    text = re.sub(
        r"^[ \t]*(?:!!!|\?\?\?\+?)\s*(\w+)(?:\s+\"([^\"]*)\")?",
        lambda m: f"{m.group(1).capitalize()}:" + (f" {m.group(2)}" if m.group(2) else ""),
        text, flags=re.M,
    )
    # 6. Attribute lists and header ids:  {: .class }  {#id}
    text = re.sub(r"\{\s*[:#.][^}]*\}", "", text)
    # 7. Remaining HTML tags (carousels, divs...). Prose only, never inside code.
    text = re.sub(r"</?[a-zA-Z][^>]*>", "", text)
    # 8. Horizontal rules and blockquote markers
    text = re.sub(r"^\s*(-{3,}|\*{3,})\s*$", "", text, flags=re.M)
    text = re.sub(r"^\s*>\s?", "", text, flags=re.M)
    # 9. Admonition bodies are indented 4 spaces. Dedent one level so they read as prose.
    text = re.sub(r"^ {4}", "", text, flags=re.M)
    # 10. Whitespace
    text = re.sub(r"[ \t]+$", "", text, flags=re.M)
    return text


def _clean_code(block: str) -> str:
    """Keep code as is, only dedent fences that sit inside an admonition."""
    indent = len(block) - len(block.lstrip(" "))
    return "\n".join(line[indent:] if line[:indent].isspace() else line for line in block.splitlines())


def clean_markdown(text: str) -> str:
    parts = [_clean_code(block) if is_code else _clean_prose(block) for is_code, block in split_fenced(text)]
    text = "\n".join(parts)
    return re.sub(r"\n{3,}", "\n\n", text).strip()
