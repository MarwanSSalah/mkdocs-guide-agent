# MkDocs Guide Agent

A local LangGraph agent that helps people use [MkDocs](https://github.com/mkdocs/mkdocs). It has two tools:

- `search_mkdocs_docs(query)`: RAG over the MkDocs user guide (`docs/user-guide/*.md`), plus screenshot search with CLIP (bonus 1)
- `get_time(timezone)`: the current date and time

It also ships as a Streamlit chat app (bonus 2). Everything runs locally with Ollama.

## Quick start

```bash
# models
ollama serve
ollama pull qwen3:4b-instruct
ollama pull nomic-embed-text

# code
git clone <this repo> && cd mkdocs-guide-agent
git clone --depth 1 https://github.com/mkdocs/mkdocs.git     # the knowledge base
python3 -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python ingest.py          # build the vector DB (add --no-images to skip CLIP)
python run_samples.py     # writes outputs/retrieval.md and outputs/traces.md
streamlit run app.py      # the chat app
pytest -q                 # tests (no Ollama needed, they use fake models)
```

No Ollama install? Run it in Docker instead (drop `--gpus all` without an NVIDIA GPU):

```bash
docker run -d --gpus all -v ollama:/root/.ollama -p 11434:11434 --name ollama ollama/ollama
docker exec ollama ollama pull qwen3:4b-instruct
docker exec ollama ollama pull nomic-embed-text
```

Or run the whole app (Ollama, models, vector DB and Streamlit) as one container (everything local, CPU only):

```bash
docker build -t mkdocs-guide-agent .
docker run -p 7860:7860 mkdocs-guide-agent      # http://localhost:7860
```

## Project layout

```
guide_agent/
  config.py       models, paths, chunk sizes (all overridable with env vars)
  cleaning.py     Markdown cleaning before embedding
  chunking.py     heading-aware chunking
  embeddings.py   nomic-embed-text (with task prefixes) and CLIP
  store.py        Chroma collections for text and images
  tools.py        search_mkdocs_docs and get_time
  agent.py        the LangGraph agent + trace helper
ingest.py         load -> clean -> chunk -> embed -> store
run_samples.py    sample questions -> outputs/
app.py            Streamlit app (bonus 2)
Dockerfile        one container: Ollama + models + vector DB + app (self-hosting, or a paid HF Docker Space)
start.sh          container entry point
tests/            pytest suite
outputs/          chunks.jsonl, retrieval.md, traces.md/.json, graph.png, graph_langgraph.png
```

---

## 1. Chunking method

**Heading-aware chunking**, written in `guide_agent/chunking.py`:

1. Split each page at its `##` and `###` headings. Headings inside code fences (like `# comment` lines in YAML) are ignored.
2. Every chunk starts with a **breadcrumb**: `Configuration > Documentation layout > nav`. A chunk then still makes sense alone, and the page and section names help retrieval.
3. Sections under 200 characters (a page intro, a heading with one line) are **merged** into the next section.
4. Sections over 1500 characters are **split at paragraph breaks**, with one short paragraph of overlap. Code blocks are never cut.
5. `README.md` (only a table of contents) and `cli.md` (only a plugin directive, no text) give no chunks.

Result: **100 chunks** from 7 pages, average ~900 characters.

**Why:** the MkDocs guide is reference docs. Each `###` heading is one setting (`site_name`, `nav`, `copyright`...), so one section = one topic = one chunk. Fixed-size chunks would cut a setting's explanation in half or mix two settings in one vector. `configuration.md` is 1289 lines, but its sections are small, so most chunks are exactly one setting. 1500 characters (~400 tokens) is well inside nomic-embed-text's context, and small enough that 4 chunks fit easily in the chat model's prompt.

## 2. Chunk cleaning

`guide_agent/cleaning.py`. Code blocks are **never changed** (only dedented when they sit inside an admonition), because the YAML examples are often the answer.

| What | Example | Becomes | Why |
|---|---|---|---|
| Link URLs | `[theme](#theme)`, `[text][ref]`, `[Meta-Data]` | `theme`, `text`, `Meta-Data` | URLs are noise in the vector; the link text has the meaning |
| Reference link definitions | `[ref]: https://...` | removed | pure URLs |
| Admonition markers | `!!! note "Heads up"` | `Note: Heads up` | keep the meaning, drop the syntax |
| Admonition indentation | 4-space indented body | dedented | reads as normal prose |
| HTML tags | `<div class="carousel">` | removed | layout markup, no meaning |
| Images | `![Add Python to PATH](../img/x.png)`, `<img alt="...">` | `(screenshot: Add Python to PATH)` | keep the alt text; images themselves go into the image index (bonus 1) |
| Attribute lists | `{: .class }`, `{#id}` | removed | styling only |
| Directives | `::: mkdocs-click ...` | removed | generated content, no text |
| Rules, `>` quote markers, extra blank lines | | removed / collapsed | noise |

Each chunk keeps metadata: `source` file, `section` breadcrumb and a `url` to the exact section on mkdocs.org (same slug rule as MkDocs), so the agent can cite a link.

## 3. Embedding model

**`nomic-embed-text`** through Ollama (768 dimensions, 274 MB, runs on CPU).

- Strong for its size on retrieval benchmarks, small and fast on CPU, and its context is much longer than our chunks, so nothing gets cut.
- It was trained with **task prefixes**. We add `search_document: ` to every chunk and `search_query: ` to every question (`NomicEmbeddings` in `embeddings.py`). Without them the ranking is worse.
- Returns normalized vectors, so cosine, dot product and Euclidean give the same ranking.

**Images (bonus 1):** **CLIP ViT-B/32** (`clip-ViT-B-32` in sentence-transformers, 512 dimensions). It puts images and text in the same vector space, so a text question can find a screenshot.

## 4. Vector DB

**Chroma**, persisted on disk in `chroma_db/`, with **cosine distance** (`{"hnsw:space": "cosine"}`; Chroma's default is L2).

- Cosine, because nomic-embed-text and CLIP are both trained with cosine similarity.
- Chroma returns a distance (`1 - cosine`). The tool shows `score = 1 - distance`, so higher is better.
- Two collections, because the vectors have different sizes and spaces:
  - `mkdocs_user_guide`: 100 text chunks (nomic, 768-d)
  - `mkdocs_images`: 10 screenshots from `docs/img/` (CLIP, 512-d). Metadata: file path, alt text and the pages that use it (found by scanning all of `docs/`).

## 5. Sample questions and retrieved context

`python run_samples.py` runs every question through the vector DB and writes the top 4 chunks with their scores to **[outputs/retrieval.md](outputs/retrieval.md)**.

| Needs | Question |
|---|---|
| Docs only | How do I add a page to the navigation? |
| Docs only | How do I deploy my docs to GitHub Pages? |
| Docs + screenshot | How do I let users switch between light and dark mode in the mkdocs theme? |
| Time only | What's today's date? |
| Time only | What time is it in Cairo right now? |
| Both tools | Give me the `copyright` line for my mkdocs.yml with the current year. |
| No tool | Hi, what can you help me with? |
| Not in the docs | How do I make MkDocs send me an email after every build? |

Top 2 text chunks (cosine similarity, section name) and the screenshots CLIP returned above the 0.24 cutoff:

| Question | Top text chunks | Screenshots (CLIP score) |
|---|---|---|
| How do I add a page to the navigation? | 0.745 Configure Pages and Navigation<br>0.713 Configure Pages and Navigation | `color_mode_toggle_menu.png` 0.275, `search.png` 0.258 |
| How do I deploy my docs to GitHub Pages? | 0.833 Project Pages<br>0.829 Deploying your docs | `color_mode_toggle_menu.png` 0.298, `mkdocs_theme_light_mode.png` 0.279 |
| How do I let users switch between light and dark mode in the mkdocs theme? | 0.792 mkdocs (theme)<br>0.681 Choosing your Theme | **`color_mode_toggle_menu.png` 0.334, `mkdocs_theme_dark_mode.png` 0.305** |
| What's today's date? | 0.548 Paths relative to the current file or site<br>0.548 dev_addr | none |
| What time is it in Cairo right now? | 0.480 mkdocs (theme)<br>0.479 Paths relative to the current file or site | none |
| Give me the `copyright` line for my mkdocs.yml with the current year. | 0.678 copyright<br>0.653 Meta-Data | `readthedocs.png` 0.282, `multipage.png` 0.281 |
| Hi, what can you help me with? | 0.592 mkdocs (theme)<br>0.575 Internal links | `win-py-install.png` 0.241, `site-name.png` 0.240 |
| How do I make MkDocs send me an email after every build? | 0.554 readthedocs<br>0.536 strict | `screenshot.png` 0.300, `readthedocs.png` 0.295 |

What this shows:

- **Docs questions** find the right section first, at 0.68 to 0.83. **Questions the docs can't answer** (the time, small talk, email) top out at 0.48 to 0.59. That gap is why the agent can say "not in the docs" instead of inventing an answer.
- **Screenshots:** the dark-mode question gets exactly the right two images, and they score highest. CLIP's scores are close together, though, so unrelated screenshots also pass the 0.24 cutoff for other questions (see Limits).
- **Query cleaning:** `search_text` drops the words "mkdocs" / "mkdocs.yml" from queries (`store.clean_query`). Every chunk is about MkDocs, so the word adds nothing, but it pulled results toward the theme *named* "mkdocs". Models add it to almost every query. Before the fix, `copyright mkdocs.yml` didn't return the copyright section at all, and the agent kept searching again.

## 6. The agent

`guide_agent/agent.py`: a LangGraph ReAct loop.

- **agent** node: `qwen3:4b-instruct` (temperature 0, no reasoning) with both tools bound and a system prompt that says when to use each tool and when to use none.
- **tools** node: `ToolNode` with `handle_tool_errors=True`, so a bad tool call goes back to the model instead of crashing.
- `tools_condition` routes to `tools` when the model asks for a tool, otherwise to `END`. `tools -> agent` is the loop, so the agent can search, then check the time, then answer.
- **Short-term memory:** `InMemorySaver` checkpointer, one `thread_id` per conversation.
- **Context management:** `trim_messages` keeps the newest ~5000 tokens of history.
- **Loop guard:** after 4 rounds of tool calls in one turn (`MAX_TOOL_ROUNDS`), the agent node stops offering tools. It pastes the tool results into the prompt as plain text and asks the model, with a prompt that doesn't mention tools, to answer from them. The same path handles a tool call the API rejects, such as a made-up tool name. Without the guard, an eager model can keep searching until LangGraph's recursion limit stops the run with an error, which happened on the "copyright line" sample.

![Agent graph](outputs/graph.png)

```mermaid
graph TD;
  __start__([__start__]) --> agent(agent: qwen3:4b-instruct);
  agent -. tool calls .-> tools(tools: search_mkdocs_docs, get_time);
  tools --> agent;
  agent -. no tool calls .-> __end__([__end__]);
```

## 7. Agent traces

`python run_samples.py` writes **[outputs/traces.md](outputs/traces.md)** (and `traces.json`): for each question, every tool the agent called, its arguments, the tool output and the final answer.

These traces were made with the **cloud backend** (`openai/gpt-oss-120b` on Groq, nomic-embed-text v1.5 through fastembed), the same setup as the live demo. The graph, tools and retrieval are the same code as the local Ollama setup.

| # | Needs | Question | Tools called |
|---|---|---|---|
| 1 | Docs only | How do I add a page to the navigation? | `search_mkdocs_docs({"query": "add page to navigation mkdocs"})` |
| 2 | Docs only | How do I deploy my docs to GitHub Pages? | `search_mkdocs_docs({"query": "deploy to GitHub Pages mkdocs"})` |
| 3 | Docs + screenshot | How do I let users switch between light and dark mode in the mkdocs theme? | `search_mkdocs_docs({"query": "dark mode toggle material theme"})` |
| 4 | Time only | What's today's date? | `get_time({"timezone": "local"})` |
| 5 | Time only | What time is it in Cairo right now? | `get_time({"timezone": "Africa/Cairo"})` |
| 6 | Both tools | Give me the `copyright` line for my mkdocs.yml with the current year. | `search_mkdocs_docs({"query": "copyright mkdocs.yml"})`, `get_time({"timezone": "local"})` |
| 7 | No tool | Hi, what can you help me with? | none |
| 8 | Not in the docs | How do I make MkDocs send me an email after every build? | `search_mkdocs_docs({"query": "email after build mkdocs"})`, `search_mkdocs_docs({"query": "plugin email mkdocs"})`, `search_mkdocs_docs({"query": "email notification mkdocs build"})`, `search_mkdocs_docs({"query": "post build hook mkdocs plugin"})` |

- Each question used the tools it needs: docs only, time only, both (6), none (7).
- **6 (both tools):** the agent searched for the `copyright` setting, called `get_time` for the year, and answered `copyright: "© 2026 Your Name or Organization"` with the source link.
- **8 (not in the docs):** the agent searched 4 times, hit the loop guard, and was made to answer. It said MkDocs has no built-in email option and showed an `on_post_build` hook instead of inventing a setting.

**Choosing the cloud model.** All 8 samples, run on each chat model the Groq key offers:

| Model | Result |
|---|---|
| `openai/gpt-oss-20b` | 7/8. On question 8 it kept searching and its forced answer failed (it calls a tool even when none is offered). |
| `openai/gpt-oss-120b` | **8/8**, usually one search per question. Chosen as the default. |
| `qwen/qwen3.8-27b` | 7/8. On question 8 it called a tool that doesn't exist (`search_mkdocs_themes`), which Groq rejects. The agent now answers without tools when that happens.

---

## Bonus 1: multimodal embeddings (CLIP)

- `ingest.py` embeds every image in `docs/img/` (`.png`, `.jpg`...) with CLIP into the `mkdocs_images` collection. `plugin-events.svg` and `plugin-events.py` are skipped (not raster images).
- `search_mkdocs_docs` embeds the query with CLIP's **text** encoder and searches the image collection. Matches above `IMAGE_MIN_SCORE` (0.24; CLIP text-image scores are low, about 0.15 to 0.35) are added to the tool output as `IMAGE: docs/img/... | score | shows: ... | used in: ...`.
- The Streamlit app shows those screenshots under the answer.

## Bonus 2: running application (Streamlit)

`streamlit run app.py`

- Chat with memory per session ("New chat" starts a new thread).
- Each answer has an expander with the tool calls, their arguments and outputs.
- Screenshots found by CLIP are shown inline.
- Sidebar shows the models, and whether Ollama and the image index are ready.

### Live demo (Streamlit Community Cloud)

Free hosts can't run Ollama, so the hosted demo uses the **cloud backend** (`BACKEND=cloud`, picked automatically when `GROQ_API_KEY` is set):

| | Local (default) | Cloud demo |
|---|---|---|
| Chat model | `qwen3:4b-instruct` (Ollama) | `openai/gpt-oss-120b` on Groq's free API |
| Text embeddings | `nomic-embed-text` (Ollama) | the same nomic-embed-text v1.5, in-process (fastembed, ONNX) |
| Images | CLIP | CLIP |
| Vector DB | `chroma_db/`, built by `ingest.py` | `chroma_db_cloud/`, built on first start |

Everything else (chunking, cleaning, tools, the LangGraph agent) is the same code. On first start the app downloads the MkDocs docs and builds the index, which takes a minute or two.

To deploy your own: at [share.streamlit.io](https://share.streamlit.io) choose this repo, `main`, `app.py`, Python 3.11, and add the secret `GROQ_API_KEY = "gsk_..."` (free key from [console.groq.com/keys](https://console.groq.com/keys)). Optional secret: `CHAT_MODEL` to use another Groq model.

## Limits

- Small models are fragile at chaining tools. `qwen3:4b-instruct` sometimes answers from memory instead of searching. Set `CHAT_MODEL=qwen3:14b` for more reliable tool use.
- CLIP is weak on screenshots of text (UI, terminals), so image matches are a hint, not a guarantee.
- CLIP's text-to-image scores sit in a narrow band (0.24 to 0.34 here), so a fixed cutoff lets some unrelated screenshots through. A higher cutoff (about 0.30) hides most of them but also drops some good matches.
- The agent's answers can vary a little between runs, even at temperature 0 (for example, how many searches it makes).
