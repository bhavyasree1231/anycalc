#!/usr/bin/env python3
import os, sys, subprocess, time, datetime

CALC_CMD = "./calc"
BUILD_CMD = ["make"]
LATENCY_WARN_SEC = 1.0
PROJECT = os.path.basename(os.getcwd())

def log_dir_for_today():
    d = datetime.date.today().strftime("%Y-%m-%d")
    p = os.path.join("logs", PROJECT, d)
    os.makedirs(p, exist_ok=True)
    return p

def append(path, text):
    with open(path, "a", encoding="utf-8") as f:
        f.write(text + ("\n" if not text.endswith("\n") else ""))

def log_files():
    base = log_dir_for_today()
    return {
        "compile": os.path.join(base, "compile.log"),
        "runtime": os.path.join(base, "runtime.log"),
        "agent":   os.path.join(base, "agent.log"),
        "session": os.path.join(base, "session.log"),
        "inputs":  os.path.join(base, "inputs.log"),
    }

def extract_result(out, err):
    for line in out.splitlines():
        if line.startswith("[[RESULT]] "):
            return "= " + line[len("[[RESULT]] "):].strip()
    for line in out.splitlines():
        s = line.strip()
        if s.startswith("= ") or s.startswith("calc> ="):
            return s[s.find('='):].strip()
    cleaned = out.replace("Welcome to the calculator! Type expressions or 'quit' to exit.","").replace("calc>","").strip()
    return cleaned if cleaned else (err.strip() if err else "")

def rebuild():
    lf = log_files()
    ts = datetime.datetime.now().isoformat(timespec="seconds")
    append(lf["compile"], f"\n[{ts}] make started")
    try:
        proc = subprocess.run(BUILD_CMD, capture_output=True, text=True)
        if proc.stdout: append(lf["compile"], "[stdout]\n"+proc.stdout)
        if proc.stderr: append(lf["compile"], "[stderr]\n"+proc.stderr)
        append(lf["compile"], f"[exit_code] {proc.returncode}")
        print("✅ Build OK." if proc.returncode==0 else "⚠️ Build failed (see compile.log)")
    except Exception as e:
        append(lf["compile"], f"[exception] {e}")
        print("⚠️ Build exception (see compile.log)")

def evaluate(expr: str):
    lf = log_files()
    ts = datetime.datetime.now().isoformat(timespec="seconds")
    append(lf["inputs"], f"[{ts}] {expr}")
    t0 = time.time()
    try:
        # SAFE: no shell, pass input via stdin
        proc = subprocess.run([CALC_CMD], input=expr+"\n", capture_output=True, text=True, timeout=10)
        dt = time.time() - t0
        out = (proc.stdout or "").strip()
        err = (proc.stderr or "").strip()
        append(lf["session"], f"[{ts}] expr={expr}\n[stdout]\n{out}\n[stderr]\n{err}\n[ms]={int(dt*1000)}\n---")
        if dt > LATENCY_WARN_SEC:
            append(lf["agent"], f"[{ts}] slow eval ({dt:.3f}s) for expr: {expr}")
        had_error = any(line.lower().startswith("error:") for line in (out+"\n"+err).splitlines())
        if had_error or proc.returncode != 0:
            append(lf["runtime"], f"[{ts}] expr={expr}\n[out]\n{out}\n[err]\n{err}\n[code]={proc.returncode}\n---")
        print(extract_result(out, err))
    except subprocess.TimeoutExpired:
        append(lf["runtime"], f"[{ts}] TIMEOUT expr={expr}")
        append(lf["agent"],   f"[{ts}] timeout >10s for expr: {expr}")
        print("error: timeout >10s")
    except Exception as e:
        append(lf["runtime"], f"[{ts}] exception expr={expr} -> {e}")
        print(f"error: exception {e}")

def main():
    os.makedirs("logs", exist_ok=True)
    print("UI started. Type math expressions, or commands: rebuild | quit")
    print(f"Project: {PROJECT}  Logs: logs/{PROJECT}/YYYY-MM-DD/")
    while True:
        try:
            s = input("ui> ").strip()
        except EOFError:
            print("\nbye!")
            return
        if not s: continue
        if s.lower() in ("quit","exit"):
            print("bye!")
            return
        if s.lower()=="rebuild":
            rebuild(); continue
        evaluate(s)

if __name__=="__main__":
    main()
