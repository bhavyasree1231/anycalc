# anycalc

[![Python](https://img.shields.io/badge/python-3.9%2B-blue)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/flask-3.0+-lightgrey)](https://flask.palletsprojects.com/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

A cross-platform scientific calculator with:

- **Two UIs**
  - Terminal (`ui.py`)
  - Web (`mini_web.py`) with keypad & scientific functions
- **Evaluator**
  - Arithmetic: `+ - * / % ^`
  - Floats & unary minus
  - Functions: `sin`, `cos`, `tan`, `sqrt`, `log`, `log10`, `exp`, `abs`
  - Constants: `pi`, `e`
  - Trig functions use **degrees**
- **Logging**
  - JSONL logs under `logs/anycalc/<YYYY-MM-DD>/`
  - Daily summaries in `logs/anycalc/summary.csv`

---

## 📸 Screenshots

### Web UI
![Web Calculator](docs/screenshot-web.png)

### Terminal UI
![Terminal Calculator](docs/screenshot-term.png)

---

## 🚀 Quick Start

### Install
```bash
git clone git@github.com:bhavyasree1231/anycalc.git
cd anycalc
python3 -m pip install -r requirements.txt --user
