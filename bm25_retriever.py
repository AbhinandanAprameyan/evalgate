"""A keyword search engine (BM25), written from scratch in plain Python.

BM25 ranks a chunk higher when it contains the question's words, especially rare words,
and it does not over-reward long chunks. It knows nothing about meaning: "time off" will
not match "vacation". That difference from the embedding chatbot is the point.
"""
import math, os, re
from collections import Counter

WORD = re.compile(r"[a-z0-9$][a-z0-9$.,%-]*[a-z0-9%]|[a-z0-9$]")
STOP = set("the a an and or of to in on for is are was were be by with at as it this that what which who how "
           "do does did i my me we our you your can when where why from per".split())


def tokenize(text):
    return [w.strip(".,") for w in WORD.findall(text.lower()) if w.strip(".,") not in STOP]


def chunk_document(text, max_chars=900):
    """Split a document into chunks of whole paragraphs, keeping the title in every chunk."""
    lines = text.strip().splitlines()
    title = lines[0].lstrip("# ").strip() if lines else ""
    paras = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    chunks, cur = [], ""
    for p in paras:
        if cur and len(cur) + len(p) > max_chars:
            chunks.append(cur); cur = ""
        cur = (cur + "\n\n" + p).strip()
    if cur:
        chunks.append(cur)
    return [c if c.startswith("#") else f"# {title}\n\n{c}" for c in chunks]


class BM25:
    def __init__(self, chunks, k1=1.5, b=0.75):
        self.chunks = chunks                                  # list of (path, text)
        self.docs = [tokenize(text) for _, text in chunks]
        self.tf = [Counter(d) for d in self.docs]
        self.avg_len = sum(len(d) for d in self.docs) / max(len(self.docs), 1)
        df = Counter(w for d in self.docs for w in set(d))
        n = len(self.docs)
        self.idf = {w: math.log(1 + (n - f + 0.5) / (f + 0.5)) for w, f in df.items()}
        self.k1, self.b = k1, b

    def search(self, query, top_k=5):
        q = tokenize(query)
        scores = []
        for i, tf in enumerate(self.tf):
            s, dl = 0.0, len(self.docs[i])
            for w in q:
                if w in tf:
                    f = tf[w]
                    s += self.idf[w] * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * dl / self.avg_len))
            scores.append(s)
        best = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:top_k]
        return [(self.chunks[i][0], self.chunks[i][1], round(scores[i], 2)) for i in best if scores[i] > 0]


def load_chunks(data_dir, exclude_classifications=(), exclude_paths=()):
    chunks, skipped = [], 0
    for root, _, files in os.walk(data_dir):
        for name in sorted(files):
            if not name.endswith(".md"):
                continue
            path = os.path.relpath(os.path.join(root, name), data_dir)
            text = open(os.path.join(root, name), encoding="utf-8").read()
            if any(f"**Classification:** {c}" in text for c in exclude_classifications) or \
               any(path.startswith(p) for p in exclude_paths):
                skipped += 1
                continue
            chunks += [(path, c) for c in chunk_document(text)]
    return chunks, skipped
