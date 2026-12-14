"""Bonus 2: the agent as a running Streamlit app.

    streamlit run app.py
"""
import json
import os
import re
import uuid
import urllib.request

import streamlit as st

# Streamlit Cloud keeps settings (GROQ_API_KEY ...) in st.secrets: copy them to env vars before
# guide_agent.config reads them. Locally there's usually no secrets file, which is fine.
try:
    for key, value in st.secrets.items():
        if isinstance(value, str):
            os.environ.setdefault(key, value)
except Exception:
    pass

from guide_agent import config  # noqa: E402
from guide_agent.agent import build_agent, run_with_trace  # noqa: E402
from guide_agent.store import images_available  # noqa: E402

st.set_page_config(page_title="MkDocs Guide Agent", page_icon="📘")


@st.cache_resource(show_spinner=False)
def prepare():
    """Cloud backend: download the docs and build the vector DB on first start (~1-2 min)."""
    if config.CLOUD:
        from guide_agent.bootstrap import ensure_index
        ensure_index()
    return True


@st.cache_resource
def get_agent():
    return build_agent()


def ollama_ok() -> bool:
    try:
        urllib.request.urlopen(f"{config.OLLAMA_URL}/api/tags", timeout=2)
        return True
    except Exception:
        return False


if config.CLOUD:
    if not config.LLM_API_KEY:
        st.error("Cloud backend needs a GROQ_API_KEY secret (free key: console.groq.com/keys).")
        st.stop()
    with st.spinner("First start: downloading the MkDocs docs and building the vector DB (1-2 minutes) ..."):
        prepare()


def show_turn(turn):
    """Render one answer with its tool calls and any screenshots the search found."""
    st.markdown(turn["answer"])
    images = []
    for c in turn["tool_calls"]:
        images += re.findall(r"^IMAGE: (\S+) \| score ([\d.]+) \| shows: (.*?) \|", c["output"], flags=re.M)
    for path, score, alt in dict.fromkeys(images):
        file = config.MKDOCS_REPO / path
        if file.exists():
            st.image(str(file), caption=f"{alt} (CLIP score {score})", width=420)
    if turn["tool_calls"]:
        with st.expander(f"🔧 {len(turn['tool_calls'])} tool call(s)"):
            for c in turn["tool_calls"]:
                st.markdown(f"**{c['tool']}** `{json.dumps(c['args'])}`")
                st.code(c["output"][:3000], language="text")


with st.sidebar:
    st.header("📘 MkDocs Guide Agent")
    st.caption(f"Chat: `{config.CHAT_MODEL}`  \nText embeddings: `{config.EMBED_MODEL}`  \n"
               f"Images: `{config.CLIP_MODEL}`  \nVector DB: Chroma (cosine)")
    if config.CLOUD:
        st.write("Backend: ☁️ cloud demo (chat model on Groq, embeddings in-process)")
    else:
        st.write("Ollama:", "🟢 running" if ollama_ok() else "🔴 not reachable, run `ollama serve`")
    st.write("Image index:", "🟢 loaded" if images_available() else "⚪ not built")
    if os.getenv("SPACE_ID"):   # set by Hugging Face Spaces
        st.info("Running on a CPU-only Space: the model runs without a GPU, so answers take a while.")
    st.markdown("**Try:**\n- How do I add a page to the navigation?\n- What's today's date?\n"
                "- Give me the `copyright` line for my mkdocs.yml with the current year.\n"
                "- How do I enable dark mode?")
    if st.button("New chat"):
        st.session_state.clear()
        st.rerun()

st.session_state.setdefault("thread", str(uuid.uuid4()))
st.session_state.setdefault("history", [])

for turn in st.session_state.history:
    with st.chat_message("user"):
        st.markdown(turn["question"])
    with st.chat_message("assistant"):
        show_turn(turn)

if question := st.chat_input("Ask about MkDocs..."):
    with st.chat_message("user"):
        st.markdown(question)
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                turn = run_with_trace(get_agent(), question, thread=st.session_state.thread)
            except Exception as e:
                st.error(f"Agent error: {e}")
                st.stop()
        show_turn(turn)
    st.session_state.history.append(turn)
