from flask import Flask, request, jsonify, send_from_directory
from util.logger_utils import AgentLogger, time_op
from core.evaluator import evaluate, EvalError
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
WEB_DIR = os.path.join(ROOT, "web")

app = Flask(__name__, static_folder=WEB_DIR, static_url_path="")
logger = AgentLogger(ui="web")

@app.get("/")
def index():
    return send_from_directory(WEB_DIR, "index.html")

@app.post("/api/eval")
def eval_api():
    data = request.get_json(force=True)
    expr = data.get("expr", "")
    try:
        with time_op(logger, op="eval_expr", extra={"len": len(expr)}):
            result = evaluate(expr)
        logger.log_runtime(input_str=expr, output_str=str(result))
        return jsonify({"ok": True, "result": str(result)})
    except EvalError as e:
        logger.log_runtime(input_str=expr, output_str="", error=str(e))
        return jsonify({"ok": False, "error": str(e)}), 400
    except Exception:
        logger.log_runtime(input_str=expr, output_str="", error="internal error")
        return jsonify({"ok": False, "error": "internal error"}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)

