# anycalc

A cross-platform scientific calculator with:

- **Two UIs**
  - Terminal (`ui.py`)
  - Web (`mini_web.py` with keypad & scientific functions)
- **Evaluator**
  - Arithmetic: `+ - * / % ^`
  - Floats
  - Unary minus
  - Functions: `sin`, `cos`, `tan`, `sqrt`, `log`, `log10`, `exp`, `abs`
  - Constants: `pi`, `e`
  - Trig functions use **degrees**
- **Logging**
  - JSONL logs under `logs/anycalc/<YYYY-MM-DD>/`
  - Daily summaries in `logs/anycalc/summary.csv`

---

## 🚀 Quick Start

### Install
```bash
git clone git@github.com:bhavyasree1231/anycalc.git
cd anycalc
python3 -m pip install -r requirements.txt --user
