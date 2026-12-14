# One container: Ollama + the Streamlit app, CPU only (self-hosting, or a Hugging Face Docker Space).
#
#   docker build -t mkdocs-guide-agent .
#   docker run -p 7860:7860 mkdocs-guide-agent      # then open http://localhost:7860

FROM ollama/ollama:latest AS ollama
# CPU only: drop the GPU runtimes (several GB)
RUN rm -rf /usr/lib/ollama/cuda_* /usr/lib/ollama/rocm* /usr/lib/ollama/vulkan*

FROM python:3.11-slim

RUN apt-get update \
 && apt-get install -y --no-install-recommends git curl ca-certificates \
 && rm -rf /var/lib/apt/lists/*
COPY --from=ollama /usr/bin/ollama /usr/bin/ollama
COPY --from=ollama /usr/lib/ollama /usr/lib/ollama

# Hugging Face runs the container as uid 1000
RUN useradd -m -u 1000 user
USER user
ENV HOME=/home/user \
    PATH=/home/user/.local/bin:$PATH \
    OLLAMA_HOST=127.0.0.1:11434 \
    OLLAMA_KEEP_ALIVE=-1 \
    PYTHONUNBUFFERED=1
WORKDIR /home/user/app

# CPU-only torch first (the default Linux wheel bundles CUDA, ~2 GB more)
RUN pip install --no-cache-dir --user torch --index-url https://download.pytorch.org/whl/cpu
COPY --chown=user requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

ARG CHAT_MODEL=qwen3:4b-instruct
ARG EMBED_MODEL=nomic-embed-text
ENV CHAT_MODEL=$CHAT_MODEL EMBED_MODEL=$EMBED_MODEL

# Bake the models into the image so the container starts without downloading them
RUN ollama serve & \
    until curl -s localhost:11434 >/dev/null; do sleep 1; done; \
    ollama pull "$CHAT_MODEL" && ollama pull "$EMBED_MODEL"

COPY --chown=user . .

# Knowledge base + vector DB (text and CLIP images), built once at image build time
RUN git clone --depth 1 https://github.com/mkdocs/mkdocs.git mkdocs
RUN ollama serve & \
    until curl -s localhost:11434 >/dev/null; do sleep 1; done; \
    python ingest.py

EXPOSE 7860
CMD ["sh", "start.sh"]
