from __future__ import annotations
import json, os, uuid
from datetime import datetime, timezone
from contextlib import contextmanager
from typing import Dict, Any, Generator

PROJECT = "anycalc"

def _today_folder(base: str = "logs") -> str:
    d = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    p = os.path.join(base, PROJECT, d)
    os.makedirs(p, exist_ok=True)
    return p

_DEF_FILES = {
    "compile": "compile.jsonl",
    "runtime": "runtime.jsonl",
    "latency": "latency.jsonl",
}

class AgentLogger:
    def __init__(self, ui: str, base: str = "logs"):
        self.ui = ui
        self.base = base
        self.session_id = uuid.uuid4().hex[:8]

    def _emit(self, event: str, payload: Dict[str, Any]):
        folder = _today_folder(self.base)
        fname = _DEF_FILES[event]
        path = os.path.join(folder, fname)
        rec = {
            "ts": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "project": PROJECT,
            "ui": self.ui,
            "session_id": self.session_id,
            "event": event,
            **payload,
        }
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    def log_compile(self, status: str, duration_ms: int, warnings: int = 0, errors: int = 0, artifact: str | None = None):
        payload = {"status": status, "duration_ms": duration_ms, "warnings": warnings, "errors": errors}
        if artifact:
            payload["artifact"] = artifact
        self._emit("compile", payload)

    def log_runtime(self, input_str: str, output_str: str, error: str | None = None):
        payload = {"input": input_str, "output": output_str}
        if error:
            payload["error"] = error
        self._emit("runtime", payload)

    def log_latency(self, op: str, duration_ms: int, extra: Dict[str, Any] | None = None):
        payload = {"op": op, "duration_ms": duration_ms}
        if extra:
            payload["extra"] = extra
        self._emit("latency", payload)

@contextmanager
def time_op(logger: AgentLogger, op: str, extra: Dict[str, Any] | None = None) -> Generator[None, None, None]:
    import time
    start = time.perf_counter()
    try:
        yield
    finally:
        dur = int((time.perf_counter() - start) * 1000)
        logger.log_latency(op=op, duration_ms=dur, extra=extra)

