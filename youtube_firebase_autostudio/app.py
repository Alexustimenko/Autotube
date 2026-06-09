"""Flask entrypoint for the local YouTube Firebase AutoStudio app."""

from flask import Flask, jsonify, render_template, request

from config import ensure_directories
from pipeline import run_pipeline


app = Flask(__name__)


@app.route("/", methods=["GET"])
def index():
    """Render the main local web interface."""
    return render_template("index.html")


@app.route("/generate-video", methods=["POST"])
def generate_video():
    """Receive Firebase AI Logic JSON and run the Python media pipeline."""
    try:
        data = request.get_json(silent=True)
        if not data:
            raise ValueError("Request body must be valid JSON.")

        result = run_pipeline(data)
        return jsonify({"success": True, "result": result})
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)}), 500


if __name__ == "__main__":
    ensure_directories()
    app.run(debug=True)
