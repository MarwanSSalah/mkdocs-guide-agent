#!/bin/sh
# Container entry point: start Ollama, preload the chat model, then serve the Streamlit app.
ollama serve &
until curl -s localhost:11434 >/dev/null; do sleep 1; done

# Load the chat model into memory now, so the first question isn't slower than the rest
curl -s localhost:11434/api/generate -d "{\"model\": \"$CHAT_MODEL\", \"keep_alive\": -1}" >/dev/null &

exec streamlit run app.py \
    --server.port 7860 --server.address 0.0.0.0 \
    --server.headless true --browser.gatherUsageStats false
