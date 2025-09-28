from __future__ import annotations
import csv, glob, json, os
from statistics import mean

BASE = os.path.join("logs", "anycalc")
SUMMARY = os.path.join(BASE, "summary.csv")

FIELDS = [
    "date", "ui",
    "compile_ok", "compile_error",
    "runtime_events",
    "latency_events", "latency_mean_ms", "latency_p95_ms"
]

def p95(vals):
    if not vals: return 0
    s = sorted(vals)
    k = int(0.95 * (len(s)-1))
    return s[k]

rows = {}

for day_path in sorted(glob.glob(os.path.join(BASE, "[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]"))):
    date = os.path.basename(day_path)
    for ui in ("terminal", "web"):
        key = (date, ui)
        compile_ok = compile_err = runtime_ev = latency_ev = 0
        latencies = []

        def scan(file, handler):
            path = os.path.join(day_path, file)
            if os.path.isfile(path):
                with open(path, "r", encoding="utf-8") as f:
                    for line in f:
                        try:
                            handler(json.loads(line))
                        except Exception:
                            continue

        def handle_compile(obj):
            nonlocal compile_ok, compile_err
            if obj.get("ui") != ui: return
            if obj.get("status") == "ok":
                compile_ok += 1
            else:
                compile_err += 1

        def handle_runtime(obj):
            nonlocal runtime_ev
            if obj.get("ui") != ui: return
            runtime_ev += 1

        def handle_latency(obj):
            nonlocal latency_ev, latencies
            if obj.get("ui") != ui: return
            latency_ev += 1
            d = obj.get("duration_ms")
            if isinstance(d, (int, float)):
                latencies.append(int(d))

        scan("compile.jsonl", handle_compile)
        scan("runtime.jsonl", handle_runtime)
        scan("latency.jsonl", handle_latency)

        rows[key] = {
            "date": date,
            "ui": ui,
            "compile_ok": compile_ok,
            "compile_error": compile_err,
            "runtime_events": runtime_ev,
            "latency_events": latency_ev,
            "latency_mean_ms": int(mean(latencies)) if latencies else 0,
            "latency_p95_ms": int(p95(latencies)) if latencies else 0,
        }

os.makedirs(BASE, exist_ok=True)
with open(SUMMARY, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=FIELDS)
    w.writeheader()
    for (_, _), row in sorted(rows.items()):
        w.writerow(row)

print(f"Wrote {SUMMARY} with {len(rows)} rows")

