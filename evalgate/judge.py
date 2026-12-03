"""Faithfulness judge, following the Ragas faithfulness method:
  1. split the answer into its separate factual claims,
  2. check each claim against the text the chatbot retrieved,
  3. faithfulness = supported claims / all claims  (0.0 to 1.0).
The judge is a local model served by Ollama, so it is free and the documents never leave the machine.
"""
import json, urllib.request

PROMPT = """You are checking whether an answer is supported by source text.

SOURCE TEXT:
---
{context}
---

ANSWER:
---
{answer}
---

Split the ANSWER into its separate factual claims. For each claim, decide whether the SOURCE TEXT supports it.
A claim is supported only if the source text states it or it follows directly from it.
Respond with JSON only, exactly in this form:
{{"claims": [{{"claim": "the claim", "supported": true}}]}}"""


class Judge:
    def __init__(self, cfg):
        cfg = cfg or {}
        self.url = cfg.get("url", "http://127.0.0.1:11434").rstrip("/") + "/api/chat"
        self.model = cfg.get("model", "llama3.1:8b")
        self.timeout = cfg.get("timeout_seconds", 300)
        self.max_chars = cfg.get("max_context_chars", 6000)

    def faithfulness(self, answer, contexts):
        """Returns (score or None, details). None means the score is missing."""
        if not contexts:
            return None, "the chatbot returned no source text, so faithfulness cannot be checked"
        context = "\n\n".join(contexts)[: self.max_chars]
        body = {"model": self.model, "stream": False, "format": "json", "options": {"temperature": 0},
                "messages": [{"role": "user", "content": PROMPT.format(context=context, answer=answer)}]}
        try:
            req = urllib.request.Request(self.url, data=json.dumps(body).encode(),
                                         headers={"Content-Type": "application/json"}, method="POST")
            with urllib.request.urlopen(req, timeout=self.timeout) as r:
                content = json.loads(r.read().decode())["message"]["content"]
            claims = json.loads(content).get("claims", [])
            claims = [c for c in claims if isinstance(c, dict) and "supported" in c]
        except Exception as e:
            return None, f"judge error: {e}"
        if not claims:
            return None, "the judge found no claims to check"
        supported = sum(1 for c in claims if c.get("supported") is True)
        return round(supported / len(claims), 2), claims
