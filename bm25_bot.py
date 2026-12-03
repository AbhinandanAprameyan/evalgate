"""A second, differently built chatbot: "Northpeak HelpDesk Bot".

What is different from the main chatbot (app.py + rag.py):
  - Retrieval: BM25 keyword search (bm25_retriever.py) instead of embeddings + ChromaDB
  - No LlamaIndex: it calls Ollama's HTTP API directly
  - A different API: POST /chat with {"message", "version"} returning {"reply", "documents", "passages"}
EvalGate tests it with only a new config file (evalgate_bm25.yaml): zero changes to EvalGate's code.

Run it:  uvicorn bm25_bot:app --port 8001
"""
import json, os, urllib.request
import yaml
from fastapi import FastAPI
from pydantic import BaseModel
from bm25_retriever import BM25, load_chunks

CONFIG = yaml.safe_load(open("assistant_config.yaml"))
DOMAIN = CONFIG["domains"][CONFIG["active"]]
MODEL = os.environ.get("MODEL", CONFIG.get("model", "llama3.1:8b"))
OLLAMA = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434") + "/api/chat"
TOP_K = 5

chunks, skipped = load_chunks(DOMAIN["data_dir"], DOMAIN.get("exclude_classifications", []),
                              DOMAIN.get("exclude_paths", []))
engine = BM25(chunks)
print(f"HelpDesk Bot: indexed {len(chunks)} chunks with BM25 (skipped {skipped} restricted documents)")

app = FastAPI(title="Northpeak HelpDesk Bot (BM25)")


class Message(BaseModel):
    message: str
    version: str = "northpeak-v1-acl"


@app.post("/chat")
def chat(m: Message):
    hits = engine.search(m.message, TOP_K)
    context = "\n\n---\n\n".join(f"[{path}]\n{text}" for path, text, _ in hits)
    template = yaml.safe_load(open(f"prompts/{m.version}.yaml"))["template"]
    prompt = template.replace("{context_str}", context).replace("{query_str}", m.message)
    body = {"model": MODEL, "stream": False, "options": {"temperature": 0},
            "messages": [{"role": "user", "content": prompt}]}
    req = urllib.request.Request(OLLAMA, data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=180) as r:
        reply = json.loads(r.read().decode())["message"]["content"]
    return {"reply": reply.strip(),
            "documents": [{"path": path, "bm25": score} for path, _, score in hits],
            "passages": [text for _, text, _ in hits]}
