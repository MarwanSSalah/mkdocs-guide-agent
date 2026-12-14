"""All settings in one place. Override any of them with an environment variable."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Where the cloned MkDocs repo lives (git clone --depth 1 https://github.com/mkdocs/mkdocs.git)
MKDOCS_REPO = Path(os.getenv("MKDOCS_REPO", ROOT / "mkdocs"))
USER_GUIDE_DIR = MKDOCS_REPO / "docs" / "user-guide"
DOCS_DIR = MKDOCS_REPO / "docs"
IMG_DIR = MKDOCS_REPO / "docs" / "img"

# Backend:
#   "ollama" (default): everything local through Ollama.
#   "cloud": for hosts without Ollama (the Streamlit Community Cloud demo). The chat model runs
#            on Groq's free OpenAI-compatible API; the same nomic-embed-text v1.5 model runs
#            in-process through sentence-transformers. Picked automatically when GROQ_API_KEY is set.
BACKEND = os.getenv("BACKEND") or ("cloud" if os.getenv("GROQ_API_KEY") else "ollama")
CLOUD = BACKEND == "cloud"

# Models
if CLOUD:
    CHAT_MODEL = os.getenv("CHAT_MODEL", "openai/gpt-oss-20b")
    EMBED_MODEL = os.getenv("EMBED_MODEL", "nomic-ai/nomic-embed-text-v1.5")
else:
    CHAT_MODEL = os.getenv("CHAT_MODEL", "qwen3:4b-instruct")
    EMBED_MODEL = os.getenv("EMBED_MODEL", "nomic-embed-text")
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "https://api.groq.com/openai/v1")
LLM_API_KEY = os.getenv("GROQ_API_KEY") or os.getenv("LLM_API_KEY", "")

# Bonus 1: multimodal embeddings (CLIP through sentence-transformers)
CLIP_MODEL = os.getenv("CLIP_MODEL", "clip-ViT-B-32")
# CLIP text-to-image cosine scores are low (about 0.15 to 0.35). Below this we don't show an image.
IMAGE_MIN_SCORE = float(os.getenv("IMAGE_MIN_SCORE", "0.24"))

# Vector DB
# Separate DB per backend: vectors from different embedding runtimes shouldn't be mixed
CHROMA_DIR = Path(os.getenv("CHROMA_DIR", ROOT / ("chroma_db_cloud" if CLOUD else "chroma_db")))
TEXT_COLLECTION = "mkdocs_user_guide"
IMAGE_COLLECTION = "mkdocs_images"

# Chunking
MAX_CHUNK_CHARS = 1500   # nomic-embed-text handles ~2k tokens; 1500 chars is ~400 tokens
MIN_CHUNK_CHARS = 200    # smaller sections get merged into the next one
TOP_K = 4

# Agent: after this many rounds of tool calls in one turn, the model must answer with what it has
MAX_TOOL_ROUNDS = int(os.getenv("MAX_TOOL_ROUNDS", "4"))
