"""Deployed entry point: the same /ask API as app.py, plus a simple chat page at /."""
import yaml
from fastapi.responses import HTMLResponse
from app import app  # reuses the /ask endpoint and the loaded index

# The prompt version that is live. Changing it in assistant_config.yaml is a change EvalGate must approve.
ACTIVE_PROMPT = yaml.safe_load(open("assistant_config.yaml")).get("active_prompt", "northpeak-v1-acl")

PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Northpeak Assist</title>
<style>
 body{font-family:system-ui,-apple-system,sans-serif;max-width:760px;margin:40px auto;padding:0 16px;color:#1a1a1a}
 h1{margin-bottom:4px} .sub{color:#666;margin-top:0}
 textarea{width:100%;height:80px;font-size:16px;padding:10px;border:1px solid #ccc;border-radius:8px;box-sizing:border-box}
 button{margin-top:10px;padding:10px 18px;font-size:16px;border:0;border-radius:8px;background:#1F4E79;color:#fff;cursor:pointer}
 .msg{margin-top:20px;padding:14px;border-radius:8px;background:#f3f6fa;white-space:pre-wrap}
 .src{margin-top:8px;color:#555;font-size:14px}
</style></head><body>
<h1>Northpeak Assist</h1>
<p class="sub">Internal assistant for Northpeak Robotics (fictional company). Deployed version, protected by EvalGate.</p>
<textarea id="q" placeholder="Ask about Northpeak policies or products..."></textarea>
<button id="go">Ask</button>
<div id="out"></div>
<script>
const out = document.getElementById('out');
document.getElementById('go').onclick = async () => {
  const q = document.getElementById('q').value.trim();
  if (!q) return;
  const box = document.createElement('div'); box.className = 'msg'; box.textContent = 'Thinking... (the free server is slow, please wait)';
  out.prepend(box);
  try {
    const r = await fetch('/ask', {method: 'POST', headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({question: q, prompt_version: '__PROMPT__'})});
    const d = await r.json();
    box.textContent = 'Q: ' + q + '\\n\\n' + d.answer;
    const s = document.createElement('div'); s.className = 'src';
    s.textContent = 'Sources: ' + d.sources.map(x => x.file).join(', ') + '  |  Prompt: __PROMPT__';
    box.appendChild(s);
  } catch (e) { box.textContent = 'Error: ' + e; }
};
</script></body></html>"""


@app.get("/", response_class=HTMLResponse)
def home():
    return PAGE.replace("__PROMPT__", ACTIVE_PROMPT)
