"""Tests that run without Ollama: cleaning, chunking, and the full pipeline with fake models.

    pytest -q
"""
import numpy as np
import pytest
from langchain_core.embeddings import DeterministicFakeEmbedding
from langchain_core.language_models import GenericFakeChatModel
from langchain_core.messages import AIMessage

from guide_agent import config, store
from guide_agent.cleaning import clean_markdown
from guide_agent.chunking import chunk_page, load_chunks, slugify

needs_repo = pytest.mark.skipif(not config.USER_GUIDE_DIR.exists(), reason="clone mkdocs first")


# ---------- cleaning ----------

def test_cleaning_strips_markup_but_keeps_code():
    md = """Intro with a [link](https://x.com) and [ref link][ref] and [Meta-Data].

!!! note "Heads up"
    Indented admonition body.

<div class="carousel"><img src="a.png" alt="Light mode"></div>

![Screenshot](img/screenshot.png)

```yaml
nav:
  - 'index.md'   # <b>keep</b> [this](too)
```

[ref]: https://example.com
"""
    out = clean_markdown(md)
    assert "https://x.com" not in out and "link" in out and "ref link" in out and "Meta-Data" in out
    assert "Note: Heads up" in out and "!!!" not in out
    assert "<div" not in out and "(screenshot: Light mode)" in out and "(screenshot: Screenshot)" in out
    assert "nav:\n  - 'index.md'   # <b>keep</b> [this](too)" in out   # code untouched
    assert "example.com" not in out


def test_slugify_matches_mkdocs():
    assert slugify("site_name") == "site_name"
    assert slugify("Configure Pages and Navigation") == "configure-pages-and-navigation"


def test_headings_inside_code_are_not_split(tmp_path):
    page = tmp_path / "p.md"
    page.write_text("# Page\n\n## Real\n\n" + "text " * 50 + "\n\n```yaml\n# not a heading\nkey: 1\n```\n")
    docs = chunk_page(page)
    assert len(docs) == 1 and "# not a heading" in docs[0].page_content
    assert docs[0].page_content.startswith("Page > Real")


@needs_repo
def test_real_user_guide_chunks():
    docs = load_chunks()
    assert 60 < len(docs) < 200
    assert all(len(d.page_content) < config.MAX_CHUNK_CHARS * 2 for d in docs)
    nav = [d for d in docs if d.metadata["section"].endswith("> nav")]
    assert nav and nav[0].metadata["url"].endswith("/configuration/#nav")


# ---------- full pipeline with fake models ----------

class FakeClip:
    def _vec(self, seed):
        v = np.random.default_rng(abs(hash(seed)) % 2**32).normal(size=16)
        return (v / np.linalg.norm(v)).tolist()

    def embed_images(self, paths):
        return [self._vec(p.name) for p in paths]

    def embed_text(self, text):
        return self._vec("color_mode_toggle_menu.png")   # always "matches" this screenshot


class ToolFakeChat(GenericFakeChatModel):
    def bind_tools(self, tools, **kwargs):
        return self


@pytest.fixture
def fake_models(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "CHROMA_DIR", tmp_path / "db")
    monkeypatch.setattr(config, "IMAGE_MIN_SCORE", 0.0)
    store.client.cache_clear()
    monkeypatch.setattr(store, "text_embeddings", lambda: DeterministicFakeEmbedding(size=64))
    monkeypatch.setattr(store, "clip", lambda: FakeClip())
    yield
    store.client.cache_clear()


@needs_repo
def test_end_to_end(fake_models):
    from guide_agent.agent import build_agent, run_with_trace
    from guide_agent.tools import format_results

    store.build_text_store(load_chunks())
    assert store.build_image_store() >= 8
    out = format_results("How do I add a page to the navigation?")
    assert out.startswith("[1] ") and "score" in out
    assert "IMAGE: docs/img/color_mode_toggle_menu.png" in out

    script = iter([
        AIMessage("", tool_calls=[{"name": "get_time", "args": {"timezone": "UTC"}, "id": "c1"}]),
        AIMessage("", tool_calls=[{"name": "search_mkdocs_docs", "args": {"query": "copyright"}, "id": "c2"}]),
        AIMessage("copyright: Copyright &copy; 2026 Me"),
        AIMessage("Hi! I help with MkDocs."),
    ])
    graph = build_agent(llm=ToolFakeChat(messages=script))
    t = run_with_trace(graph, "copyright line with current year", thread="a")
    assert [c["tool"] for c in t["tool_calls"]] == ["get_time", "search_mkdocs_docs"]
    assert "UTC" in t["tool_calls"][0]["output"] and "[1] " in t["tool_calls"][1]["output"]
    assert t["answer"].startswith("copyright:")
    t2 = run_with_trace(graph, "hi", thread="a")    # same thread: only this turn is reported
    assert t2["tool_calls"] == [] and t2["answer"].startswith("Hi!")
    mermaid = graph.get_graph().draw_mermaid()
    assert "agent" in mermaid and "tools" in mermaid


def test_loop_guard_forces_an_answer():
    """A model that always wants another tool call must still end with an answer."""
    from langchain_core.tools import tool

    from guide_agent.agent import build_agent, run_with_trace

    @tool
    def ping(x: str) -> str:
        """Test tool."""
        return "pong"

    calls = (AIMessage("", tool_calls=[{"name": "ping", "args": {"x": str(i)}, "id": f"p{i}"}])
             for i in range(100))
    graph = build_agent(llm=ToolFakeChat(messages=calls), tools=[ping], max_tool_rounds=3)
    t = run_with_trace(graph, "loop forever")
    assert len(t["tool_calls"]) == 3     # the 4th call was dropped by the guard
    assert t["answer"]                   # and the turn still ends with an answer


def test_get_time_bad_timezone():
    from guide_agent.tools import get_time
    assert "Unknown timezone" in get_time.invoke({"timezone": "Africa/Lisbon"})
    assert "Africa/Cairo" in get_time.invoke({"timezone": "Africa/Cairo"})
