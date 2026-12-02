#!/bin/bash
# Start the model server, then the chatbot (web page + API) on port 7860
ollama serve > /tmp/ollama.log 2>&1 &
sleep 5
exec uvicorn web:app --host 0.0.0.0 --port 7860
