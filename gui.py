#!/usr/bin/env python3
import tkinter as tk
from tkinter import ttk
import subprocess, shlex, time, os, datetime

CALC_CMD = "./calc"
BUILD_CMD = ["make"]
LATENCY_WARN_SEC = 1.0

def log_dir_today():
    d = datetime.date.today().strftime("%Y-%m-%d")
    p = os.path.join("logs", d)
    os.makedirs(p, exist_ok=True)
    return p

def append(path, txt):
    with open(path, "a", encoding="utf-8") as f:
        f.write(txt + ("\n" if not txt.endswith("\n") else ""))

def log_files():
    base = log_dir_today()
    return {
        "compile": os.path.join(base,"compile.log"),
        "runtime": os.path.join(base,"runtime.log"),
        "agent":   os.path.join(base,"agent.log"),
        "session": os.path.join(base,"session.log"),
        "inputs":  os.path.join(base,"inputs.log"),
    }

def rebuild():
    lf = log_files()
    ts = datetime.datetime.now().isoformat(timespec="seconds")
    append(lf["compile"], f"\n[{ts}] make started")
    proc = subprocess.run(BUILD_CMD, capture_output=True, text=True)
    if proc.stdout: append(lf["compile"], "[stdout]\n"+proc.stdout)
    if proc.stderr: append(lf["compile"], "[stderr]\n"+proc.stderr)
    append(lf["compile"], f"[exit_code] {proc.returncode}")
    outbox.configure(state="normal"); outbox.insert("end", "Build OK.\n" if proc.returncode==0 else "Build FAILED (see compile.log)\n"); outbox.see("end"); outbox.configure(state="disabled")

def evaluate():
    expr = entry.get().strip()
    if not expr: return
    lf = log_files()
    ts = datetime.datetime.now().isoformat(timespec="seconds")
    append(lf["inputs"], f"[{ts}] {expr}")

    cmd = f'printf "%s\\n" "{expr}" | {shlex.quote(CALC_CMD)}'
    t0 = time.time()
    try:
        proc = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=10)
        dt = time.time() - t0
        out = (proc.stdout or "").strip()
        err = (proc.stderr or "").strip()
        append(lf["session"], f"[{ts}] expr={expr}\n[stdout]\n{out}\n[stderr]\n{err}\n[ms]={int(dt*1000)}\n---")
        if dt > LATENCY_WARN_SEC:
            append(lf["agent"], f"[{ts}] slow eval {dt:.3f}s for {expr}")

        had_error = any(line.lower().startswith("error:") for line in (out+"\n"+err).splitlines())
        if had_error or proc.returncode != 0:
            append(lf["runtime"], f"[{ts}] expr={expr}\n[out]\n{out}\n[err]\n{err}\n[code]={proc.returncode}\n---")
            try:
                subprocess.run(["osascript","-e",f'display notification "Error on: {expr}" with title "Calculator Agent"'], check=False)
            except Exception:
                pass

        # show last "= ..." line or stdout
        res = ""
        for line in out.splitlines():
            if line.strip().startswith("= "):
                res = line.strip()
        if not res: res = out if out else err
        outbox.configure(state="normal"); outbox.insert("end", f"{expr}  ->  {res}\n"); outbox.see("end"); outbox.configure(state="disabled")
        entry.delete(0,"end")
    except subprocess.TimeoutExpired:
        append(lf["runtime"], f"[{ts}] TIMEOUT {expr}")
        outbox.configure(state="normal"); outbox.insert("end", f"{expr}  ->  error: timeout\n"); outbox.see("end"); outbox.configure(state="disabled")

# ---- UI ----
root = tk.Tk()
root.title("Calculator UI + Agent")
frm = ttk.Frame(root, padding=10); frm.grid(sticky="nsew")
root.columnconfigure(0, weight=1); root.rowconfigure(0, weight=1)

entry = ttk.Entry(frm, width=40); entry.grid(row=0, column=0, padx=(0,8), sticky="ew")
btn_eval = ttk.Button(frm, text="Evaluate", command=evaluate); btn_eval.grid(row=0, column=1)
btn_build= ttk.Button(frm, text="Rebuild",  command=rebuild);  btn_build.grid(row=0, column=2)

outbox = tk.Text(frm, height=18, width=70, state="disabled")
outbox.grid(row=1, column=0, columnspan=3, pady=(10,0), sticky="nsew")
frm.columnconfigure(0, weight=1); frm.rowconfigure(1, weight=1)

entry.focus()
root.mainloop()
