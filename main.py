from flask import Flask, jsonify, request
import os

app = Flask(__name__)
API_KEY = os.getenv("API_KEY", "")


@app.get("/")
def home():
    return jsonify({
        "name": "TZR PAPA API",
        "status": "online",
        "version": "1.0.0"
    })


@app.get("/health")
def health():
    return jsonify({"status": "healthy"})


@app.get("/profile")
def profile():
    supplied_key = request.headers.get("X-API-Key", "")
    if not API_KEY or supplied_key != API_KEY:
        return jsonify({
            "status": "error",
            "message": "Unauthorized"
        }), 401

    return jsonify({
        "status": "success",
        "message": "API authentication successful"
    })


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    app.run(host="0.0.0.0", port=port)
