"""The agent's two tools."""
from datetime import datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from langchain_core.tools import tool

from . import config
from .store import search_images, search_text


def format_results(query: str, k: int = config.TOP_K) -> str:
    parts = []
    for i, (doc, score) in enumerate(search_text(query, k=k), 1):
        m = doc.metadata
        parts.append(f"[{i}] {m['section']}\nsource: {m['source']} | {m['url']} | score {score:.3f}\n\n{doc.page_content}")
    text = "\n\n---\n\n".join(parts) or "No results."

    images = search_images(query)
    if images:
        lines = [f"IMAGE: {m['path']} | score {s:.3f} | shows: {m['alt']} | used in: {m['pages']}" for m, s in images]
        text += "\n\n---\n\nRelated screenshots:\n" + "\n".join(lines)
    return text


@tool
def search_mkdocs_docs(query: str) -> str:
    """Search the official MkDocs user guide (installation, writing docs, navigation, mkdocs.yml
    configuration options, themes, customizing, localizing, deploying). Use it for ANY question
    about how to use or configure MkDocs. `query` should be a short search phrase, e.g.
    'add page to nav' or 'copyright setting'."""
    return format_results(query)


@tool
def get_time(timezone: str = "local") -> str:
    """Get the current date and time. Use it whenever the answer depends on today's date,
    the current year, or the time. `timezone` is an IANA name like 'Europe/London',
    'Africa/Cairo' or 'America/New_York', or 'local' for the server's time."""
    try:
        now = datetime.now().astimezone() if timezone == "local" else datetime.now(ZoneInfo(timezone))
    except (ZoneInfoNotFoundError, ValueError):
        return f"Unknown timezone '{timezone}'. Use an IANA name like 'Europe/Paris', or 'local'."
    return now.strftime(f"%A %d %B %Y, %H:%M:%S ({timezone}, UTC%z)")


TOOLS = [search_mkdocs_docs, get_time]
