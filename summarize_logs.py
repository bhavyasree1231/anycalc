#!/usr/bin/env python3
import os, re, sys, datetime, statistics as st, csv, subprocess

project = sys.argv[1] if len(sys.argv) > 1 else os.path.basename(os.getcwd())
day     = sys.argv[2] if len(sys.argv) > 2 else datetime.date.today().strftime("%Y-%m-%d")

base = os.path.join("logs", project, day)
if not os.path.isdir(base):
    print(f"no logs for {project}/{day} in {base}")
    sys.exit(1)

def read(p):
    try:
        with open(p, "r", encoding="utf-8") as f: return f.read()
    except: return ""

inputs   = [x for x in read(os.path.join(base, "inputs.log")).splitlines() if x.strip()]
runtime  = read(os.path.join(base, "runtime.log"))
session  = read(os.path.join(base, "session.log"))

lat = [int(m.group(1)) for m in re.finditer(r"\[ms\]=(\d+)", session)]

def pct(v, p):
    if not v: return 0
    vs = sorted(v); i = max(0, min(len(vs)-1, int(round((p/100)*(len(vs)-1)))))
    return vs[i]

error_count = len(re.findall(r'^\[', runtime, flags=re.M))
avg_ms = int(st.mean(lat)) if lat else 0
p95_ms = pct(lat,95) if lat else 0
max_ms = max(lat) if lat else 0

print(f"=== Summary for {project} / {day} ===")
print(f"inputs:         {len(inputs)}")
print(f"errors:        {error_count}")
print(f"latency (ms):   avg={avg_ms}, p95={p95_ms}, max={max_ms}")
print(f"logs folder:    {base}")

csv_path = os.path.join("logs", project, "summary.csv")
os.makedirs(os.path.dirname(csv_path), exist_ok=True)
exists = os.path.exists(csv_path)
with open(csv_path, "a", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    if not exists:
        w.writerow(["date","inputs","errors","avg_ms","p95_ms","max_ms"])
    w.writerow([day, len(inputs), error_count, avg_ms, p95_ms, max_ms])

# macOS notification (best-effort)
msg = None
if error_count > 0:
    msg = f"{project}: {error_count} error(s) on {day}"
elif p95_ms > 2000:
    msg = f"{project}: high p95 {p95_ms}ms on {day}"
if msg:
    try:
        subprocess.run(["osascript","-e",f'display notification "{msg}" with title "Calculator Agent"'], check=False)
    except Exception:
        pass
