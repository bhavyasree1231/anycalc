#!/usr/bin/env python3
from http.server import HTTPServer, BaseHTTPRequestHandler
import urllib.parse, subprocess, os, datetime, time, html

CALC_CMD = "./calc"
BUILD_CMD = ["make"]
LATENCY_WARN_SEC = 1.0
PROJECT = os.path.basename(os.getcwd())

def log_dir_today():
    d = datetime.date.today().strftime("%Y-%m-%d")
    p = os.path.join("logs", PROJECT, d); os.makedirs(p, exist_ok=True); return p

def append(p, t):
    with open(p, "a", encoding="utf-8") as f: f.write(t + ("\n" if not t.endswith("\n") else ""))

def extract_result(out, err):
    for line in out.splitlines():
        if line.startswith("[[RESULT]] "):
            return "= " + line[len("[[RESULT]] "):].strip()
    for line in out.splitlines():
        s=line.strip()
        if s.startswith("= ") or s.startswith("calc> ="):
            return s[s.find('='):].strip()
    cleaned = out.replace("Welcome to the calculator! Type expressions or 'quit' to exit.","").replace("calc>","").strip()
    return cleaned if cleaned else (err.strip() if err else "")

def evaluate(expr):
    base = log_dir_today()
    inputs  = os.path.join(base,"inputs.log")
    runtime = os.path.join(base,"runtime.log")
    session = os.path.join(base,"session.log")
    agent   = os.path.join(base,"agent.log")
    ts = datetime.datetime.now().isoformat(timespec="seconds")
    append(inputs, f"[{ts}] {expr}")
    t0=time.time()
    proc = subprocess.run([CALC_CMD], input=expr+"\n", capture_output=True, text=True, timeout=10)
    dt=time.time()-t0
    out=(proc.stdout or "").strip(); err=(proc.stderr or "").strip()
    append(session, f"[{ts}] expr={expr}\n[stdout]\n{out}\n[stderr]\n{err}\n[ms]={int(dt*1000)}\n---")
    if dt>LATENCY_WARN_SEC: append(agent, f"[{ts}] slow {dt:.3f}s on {expr}")
    if any(l.lower().startswith("error:") for l in (out+"\n"+err).splitlines()) or proc.returncode!=0:
        append(runtime, f"[{ts}] expr={expr}\n[out]\n{out}\n[err]\n{err}\n[code]={proc.returncode}\n---")
    return extract_result(out, err)

def rebuild():
    base = log_dir_today()
    compile_log = os.path.join(base, "compile.log")
    ts = datetime.datetime.now().isoformat(timespec="seconds")
    append(compile_log, f"\n[{ts}] make started")
    proc = subprocess.run(BUILD_CMD, capture_output=True, text=True)
    if proc.stdout: append(compile_log, "[stdout]\n"+proc.stdout)
    if proc.stderr: append(compile_log, "[stderr]\n"+proc.stderr)
    append(compile_log, f"[exit_code] {proc.returncode}")
    return ("Build OK." if proc.returncode == 0 else "Build FAILED (see compile.log)")

HTML = """<!doctype html>
<meta charset="utf-8">
<title>Calculator (Agent)</title>
<style>
 body{font-family:system-ui,Arial;margin:2rem;max-width:900px}
 input[type=text]{width:360px;padding:.45rem}
 button{padding:.45rem .9rem;margin:.25rem .25rem}
 .row{margin:.6rem 0}
 .res{margin-top:1rem;white-space:pre-wrap}
 .muted{color:#666}
 .examples{margin:.75rem 0}
</style>
<h2>Calculator (Agent Logger) — Project: %PROJECT%</h2>

<form method="post" class="row">
  <input type="hidden" name="action" value="eval">
  <input id="expr" name="expr" type="text" placeholder="2^3^2  or  x = 3" autofocus>
  <button>Evaluate</button>
  <span class="muted">Logs: logs/%PROJECT%/%TODAY%</span>
</form>

<form method="post" class="row">
  <input type="hidden" name="action" value="rebuild">
  <button>Rebuild (make)</button>
</form>

<div class="examples">
  <b>Try:</b>
  <button type="button" onclick="fill('2+2')">2+2</button>
  <button type="button" onclick="fill('7 - 3 * 2')">7 - 3 * 2</button>
  <button type="button" onclick="fill('3.5 * 2')">3.5 * 2</button>
  <button type="button" onclick="fill('7 % 3')">7 % 3</button>
  <button type="button" onclick="fill('2^3^2')">2^3^2</button>
  <button type="button" onclick="fill('-2^2')">-2^2</button>
  <button type="button" onclick="fill('(-2)^2')">(-2)^2</button>
  <button type="button" onclick="fill('2.5 ^ 2')">2.5 ^ 2</button>
  <button type="button" onclick="fill('x = 3')">x = 3</button>
  <button type="button" onclick="fill('x^2 + 1')">x^2 + 1</button>
  <button type="button" onclick="fill('sqrt(9)')">sqrt(9)</button>
  <button type="button" onclick="fill('sin(0)')">sin(0)</button>
  <button type="button" onclick="fill('cos(0)')">cos(0)</button>
  <button type="button" onclick="fill('log(2.718281828)')">log(2.718281828)</button>
  <button type="button" onclick="fill('exp(1)')">exp(1)</button>
  <button type="button" onclick="fill('abs(-2.5)')">abs(-2.5)</button>
  <!-- error tests -->
  <button type="button" onclick="fill('7 / 0')">7 / 0</button>
  <button type="button" onclick="fill('7 % 0')">7 % 0</button>
  <button type="button" onclick="fill('2**3')">2**3</button>
  <button type="button" onclick="fill('(2+3')">(2+3</button>
  <button type="button" onclick="fill('foo(5)')">foo(5)</button>
  <button type="button" onclick="fill('z + 1')">z + 1</button>
</div>

<div class="res">%RESULT%</div>
<script>
function fill(x){ document.getElementById('expr').value = x; }
</script>
"""

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        today = datetime.date.today().isoformat()
        page = HTML.replace("%RESULT%", "").replace("%TODAY%", today).replace("%PROJECT%", PROJECT)
        self._respond(page)

    def do_POST(self):
        length = int(self.headers.get("Content-Length","0"))
        data = urllib.parse.parse_qs(self.rfile.read(length).decode("utf-8"))
        action = (data.get("action",["eval"])[0] or "eval").lower()
        today = datetime.date.today().isoformat()

        if action == "rebuild":
            msg = rebuild()
            body = HTML.replace("%RESULT%", html.escape(msg)).replace("%TODAY%", today).replace("%PROJECT%", PROJECT)
            self._respond(body); return

        expr = (data.get("expr",[""])[0]).strip()
        result = evaluate(expr) if expr else ""
        safe = f"<b>{html.escape(expr)}</b> → {html.escape(result)}" if expr else ""
        body = HTML.replace("%RESULT%", safe).replace("%TODAY%", today).replace("%PROJECT%", PROJECT)
        self._respond(body)

    def _respond(self, body):
        body = body.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type","text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

if __name__ == "__main__":
    os.makedirs("logs", exist_ok=True)
    addr=("127.0.0.1", 8000)
    print(f"Serving on http://{addr[0]}:{addr[1]}  (Ctrl+C to stop)")
    HTTPServer(addr, Handler).serve_forever()
