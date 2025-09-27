# core/evaluator.py
from __future__ import annotations
import operator, re, shutil, subprocess
from typing import List

class EvalError(Exception): pass

def evaluate(expr: str) -> str:
    expr = expr.strip()
    if not expr:
        return ""
    # If you later add a native binary at ./bin/anycalc, this will prefer it:
    native = shutil.which("./bin/anycalc")
    if native:
        try:
            out = subprocess.check_output([native, expr], text=True, stderr=subprocess.STDOUT, timeout=2.0)
            return out.strip()
        except subprocess.CalledProcessError as e:
            raise EvalError(e.output.strip() or "native evaluation error")
        except Exception:
            pass  # fall back below
    return str(_fallback_eval(expr))

# ---- Python fallback (supports + - * / % ^, floats, unary minus, ^ right-assoc) ----

OPS = {
    "+": (1, operator.add, "L"),
    "-": (1, operator.sub, "L"),
    "*": (2, operator.mul, "L"),
    "/": (2, operator.truediv, "L"),
    "%": (2, operator.mod, "L"),
    "^": (3, operator.pow, "R"),  # right-associative
}

NUM = re.compile(r"\d+(?:\.\d+)?")

def _tokenize(s: str) -> List[str]:
    tokens: List[str] = []
    i = 0
    while i < len(s):
        c = s[i]
        if c.isspace():
            i += 1; continue
        if c in "+-*/%^()":
            # unary minus => insert 0 before '-'
            if c == "-" and (len(tokens) == 0 or tokens[-1] in OPS or tokens[-1] == "("):
                tokens.append("0")
            tokens.append(c)
            i += 1; continue
        m = NUM.match(s, i)
        if m:
            tokens.append(m.group(0)); i = m.end(); continue
        raise EvalError(f"invalid character at {i}: {c!r}")
    return tokens

def _to_rpn(tokens: List[str]) -> List[str]:
    out: List[str] = []
    stack: List[str] = []
    for t in tokens:
        if t in OPS:
            prec_t, _, assoc_t = OPS[t]
            while stack and stack[-1] in OPS:
                prec_s, _, _ = OPS[stack[-1]]
                if (assoc_t == "L" and prec_t <= prec_s) or (assoc_t == "R" and prec_t < prec_s):
                    out.append(stack.pop())
                else:
                    break
            stack.append(t)
        elif t == "(":
            stack.append(t)
        elif t == ")":
            while stack and stack[-1] != "(":
                out.append(stack.pop())
            if not stack: raise EvalError("mismatched parentheses")
            stack.pop()
        else:
            out.append(t)
    while stack:
        top = stack.pop()
        if top in ("(", ")"): raise EvalError("mismatched parentheses")
        out.append(top)
    return out

def _fallback_eval(s: str) -> float:
    tokens = _tokenize(s)
    rpn = _to_rpn(tokens)
    st: List[float] = []
    for t in rpn:
        if t in OPS:
            if len(st) < 2: raise EvalError("syntax error")
            b = st.pop(); a = st.pop()
            _, fn, _ = OPS[t]
            try:
                st.append(fn(a, b))
            except ZeroDivisionError:
                raise EvalError("division by zero")
        else:
            st.append(float(t))
    if len(st) != 1:
        raise EvalError("syntax error")
    val = st[0]
    return int(val) if abs(val - int(val)) < 1e-12 else val

