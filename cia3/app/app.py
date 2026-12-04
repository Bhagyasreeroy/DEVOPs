"""CIA-III sample service: a small orders API with Prometheus metrics."""
import os
import random
import socket
import time

from flask import Flask, Response, jsonify, request
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Gauge, Histogram, generate_latest

VERSION = os.getenv("APP_VERSION", "dev")
POD = socket.gethostname()

app = Flask(__name__)

REQUESTS = Counter("app_requests_total", "HTTP requests", ["endpoint", "status"])
LATENCY = Histogram("app_request_duration_seconds", "Request latency", ["endpoint"],
                    buckets=(0.05, 0.1, 0.25, 0.5, 1, 2))
ORDERS = Counter("app_orders_created_total", "Orders created")
INFO = Gauge("app_info", "Build information", ["version"])
INFO.labels(VERSION).set(1)

# Fault injection for the alert demo: /chaos?error_rate=0.5
CHAOS = {"error_rate": 0.0}


@app.before_request
def _start():
    request._t = time.time()


@app.after_request
def _record(resp):
    if request.path not in ("/metrics", "/health"):
        LATENCY.labels(request.path).observe(time.time() - request._t)
        REQUESTS.labels(request.path, str(resp.status_code)).inc()
    return resp


@app.route("/")
def index():
    return jsonify(service="cia3-app", version=VERSION, pod=POD)


@app.route("/api/orders", methods=["GET", "POST"])
def orders():
    time.sleep(random.uniform(0.01, 0.1))
    if random.random() < CHAOS["error_rate"]:
        return jsonify(error="order service failure"), 500
    if request.method == "POST":
        ORDERS.inc()
        return jsonify(status="created"), 201
    return jsonify(orders=[{"id": 1, "item": "keyboard"}, {"id": 2, "item": "monitor"}])


@app.route("/health")
def health():
    return jsonify(status="ok", version=VERSION)


@app.route("/chaos")
def chaos():
    CHAOS["error_rate"] = float(request.args.get("error_rate", 0))
    return jsonify(pod=POD, **CHAOS)


@app.route("/metrics")
def metrics():
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)
