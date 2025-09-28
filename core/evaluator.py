from __future__ import annotations
import math, operator, re, shutil, subprocess
from typing import List

class EvalError(Exception): pass

def evaluate(expr: str) -> str:
    expr = expr.strip()
    if not expr:
        return ""
    # Prefer native CLI at ./bin/anycalc if you add one later
    native = shutil.which("./bin/anycalc")
    if native:
        try:
            out = subprocess.check_output([native, expr], text=True, stderr=subprocess.STDOUT, timeout=2.0)
            return out.strip()
        except subprocess.CalledProcessError as e:
            raise EvalError(e.output.strip() or "native evaluation error")
        except Exception:
            pass  # fall back to Python evaluator
    return str(_fallback_eval(expr))

# ---- Scientific fallback (floats, unary -, + - * / % ^, funcs, constants) ----
# Operators: precedence, function, associativity
OPS = {
    "+": (1, operator.add, "L"),
    "-": (1, operator.sub, "L"),
    "*": (2, operator.mul, "L"),
    "/": (2, operator.truediv, "L"),
    "%": (2, operator.mod, "L"),
    "^": (3, operator.pow, "R"),  # right-associative
}

# Trig functions expect DEGREES
def _sin_deg(x): return math.sin(math.radians(x))
def _cos_deg(x): return math.cos(math.radians(x))
def _tan_deg(x): return math.tan(math.radians(x))

FUNCS = {
    "sin": _sin_deg,     # degrees
    "cos": _cos_deg,     # degrees
    "tan": _tan_deg,     # degrees
    "log": math.log,     # natural log
    "log10": math.log10, # base-10 log
    "sqrt": math.sqrt,
    "exp": math.exp,
    "abs": abs,
}

CONSTS = {"pi": math.pi, "e": math.e}

TOKEN_RE = re.compile(r"\d+(?:\.\d+)?|[A-Za-z_][A-Za-z0-9_]*|[()+\-*/%^]")

def _tokenize(s: str) -> List[str]:
    raw = TOKEN_RE.findall(s)
    tokens: List[str] = []
    for i, t in enumerate(raw):
        # unary minus
        if t == "-" and (i == 0 or raw[i-1] in OPS or raw[i-1] == "("):
            tokens.append("0")
        tokens.append(t)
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
        elif t in FUNCS:
            stack.append(t)
        elif t in CONSTS or t[0].isdigit():
            out.append(t)
        elif t == "(":
            stack.append(t)
        elif t == ")":
            while stack and stack[-1] != "(":
                out.append(stack.pop())
            if not stack: raise EvalError("mismatched parentheses")
            stack.pop()  # pop '('
            if stack and stack[-1] in FUNCS:
                out.append(stack.pop())
        else:
            raise EvalError(f"unknown token {t}")
    while stack:
        top = stack.pop()
        if top in ("(", ")"): raise EvalError("mismatched parentheses")
        out.append(top)
    return out

def _fallback_eval(expr: str) -> float:
    tokens = _tokenize(expr)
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
        elif t in FUNCS:
            if not st: raise EvalError("syntax error")
            a = st.pop()
            st.append(FUNCS[t](a))
        elif t in CONSTS:
            st.append(CONSTS[t])
        else:
            st.append(float(t))
    if len(st) != 1:
        raise EvalError("syntax error")
    val = st[0]
    return int(val) if abs(val - int(val)) < 1e-12 else val

