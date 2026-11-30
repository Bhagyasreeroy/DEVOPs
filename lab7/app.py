import os
from flask import Flask, jsonify

app = Flask(__name__)
VERSION = os.environ.get("APP_VERSION", "dev")


@app.route("/")
def index():
    return f"<h1>Lab 7 CI/CD demo</h1><p>Deployed version: {VERSION}</p>"


@app.route("/health")
def health():
    return jsonify(status="ok", version=VERSION)


def add(a, b):
    return a + b


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
