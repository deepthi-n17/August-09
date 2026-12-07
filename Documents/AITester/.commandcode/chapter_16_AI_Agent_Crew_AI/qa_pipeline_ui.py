"""Tiny web UI for the QA pipeline (stdlib only, no extra installs).

Run:  uv run python qa_pipeline_ui.py   then open http://127.0.0.1:8000
"""

import json
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from test_06_QAPipeline import run_pipeline

PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>QA Pipeline</title>
<script src="https://cdn.jsdelivr.net/npm/marked@12.0.2/marked.min.js"></script>
<style>
:root{--bg:#f6f7f9;--card:#fff;--fg:#1b1f24;--muted:#6a737d;--accent:#2f6fed;--bd:#d8dce1;--code:#f0f2f5}
@media(prefers-color-scheme:dark){:root{--bg:#14171a;--card:#1d2125;--fg:#e6e8ea;--muted:#9aa4ad;--accent:#6b9bff;--bd:#2f353b;--code:#262b30}}
body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.5 system-ui,sans-serif}
main{max-width:960px;margin:0 auto;padding:24px 16px}
h1{font-size:22px;margin:0 0 4px}.sub{color:var(--muted);margin:0 0 20px}
form{display:flex;gap:8px;flex-wrap:wrap}
input{flex:1;min-width:180px;padding:10px 12px;border:1px solid var(--bd);border-radius:8px;background:var(--card);color:var(--fg);font-size:15px}
button{padding:10px 18px;border:0;border-radius:8px;background:var(--accent);color:#fff;font-size:15px;cursor:pointer}
button:disabled{opacity:.6;cursor:wait}
#status{margin:16px 0;color:var(--muted)}#status.err{color:#d73a49}
.tabs{display:flex;gap:4px;border-bottom:1px solid var(--bd);margin-top:16px;flex-wrap:wrap}
.tab{background:none;color:var(--muted);border-radius:8px 8px 0 0;padding:8px 14px}
.tab.on{color:var(--fg);background:var(--card);border:1px solid var(--bd);border-bottom-color:var(--card)}
.panel{background:var(--card);border:1px solid var(--bd);border-top:0;padding:16px;overflow-x:auto}
table{border-collapse:collapse;font-size:13px}th,td{border:1px solid var(--bd);padding:6px 8px;vertical-align:top}
pre{background:var(--code);padding:12px;border-radius:8px;overflow-x:auto}code{font-size:13px}
.dl{float:right;font-size:13px;padding:4px 10px;background:none;color:var(--accent);border:1px solid var(--bd)}
[hidden]{display:none}
</style></head><body><main>
<h1>QA Pipeline</h1>
<p class="sub">Enter a Jira ticket ID to generate a test plan, test cases and Playwright tests.</p>
<form id="f"><input id="id" placeholder="e.g. VWO-48" required pattern="[A-Za-z][A-Za-z0-9]+-\\d+" autofocus>
<button id="go">Generate</button></form>
<div id="status"></div>
<div id="out" hidden>
 <div class="tabs" id="tabs"></div><div class="panel" id="panel"></div>
</div>
<script>
const NAMES=["test_plan.md","test_cases.md","playwright_tests.md"];let data={};
const $=id=>document.getElementById(id);
function show(n){
  document.querySelectorAll(".tab").forEach(t=>t.classList.toggle("on",t.dataset.n===n));
  $("panel").innerHTML='<button class="dl" id="dl">Download</button>'+marked.parse(data[n]||"");
  $("dl").onclick=()=>{const a=document.createElement("a");
    a.href=URL.createObjectURL(new Blob([data[n]],{type:"text/markdown"}));a.download=n;a.click()};
}
$("f").onsubmit=async e=>{
  e.preventDefault();const b=$("go"),s=$("status");
  b.disabled=true;s.className="";s.textContent="Running 4 agents - this can take a few minutes...";$("out").hidden=true;
  try{
    const r=await fetch("/api/run",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({ticket:$("id").value})});
    const j=await r.json();if(!r.ok)throw new Error(j.error||r.statusText);
    data=j;$("tabs").innerHTML=NAMES.map(n=>`<button class="tab" data-n="${n}">${n}</button>`).join("");
    document.querySelectorAll(".tab").forEach(t=>t.onclick=()=>show(t.dataset.n));
    s.textContent="Done. Saved to "+j.output_dir;$("out").hidden=false;show(NAMES[0]);
  }catch(err){s.className="err";s.textContent="Error: "+err.message}
  b.disabled=false;
};
</script></main></body></html>"""


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype="application/json"):
        data = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", f"{ctype}; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/":
            self._send(200, PAGE, "text/html")
        else:
            self._send(404, json.dumps({"error": "not found"}))

    def do_POST(self):
        if self.path != "/api/run":
            return self._send(404, json.dumps({"error": "not found"}))
        try:
            length = int(self.headers.get("Content-Length", 0))
            ticket = json.loads(self.rfile.read(length)).get("ticket", "").strip()
            if not re.fullmatch(r"[A-Za-z][A-Za-z0-9]+-\d+", ticket):
                return self._send(400, json.dumps({"error": "Invalid ticket ID format (expected e.g. VWO-48)"}))
            self._send(200, json.dumps(run_pipeline(ticket)))
        except ValueError as e:
            self._send(400, json.dumps({"error": str(e)}))
        except Exception as e:
            self._send(500, json.dumps({"error": f"{type(e).__name__}: {e}"}))


if __name__ == "__main__":
    print("QA Pipeline UI -> http://127.0.0.1:8000")
    ThreadingHTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
