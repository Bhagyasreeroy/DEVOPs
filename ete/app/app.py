"""Cats vs Dogs voting application."""
import os
import socket
import threading
import time

from flask import Flask, jsonify, render_template_string, request
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Gauge, Histogram, generate_latest

app = Flask(__name__)

VERSION = os.getenv("APP_VERSION", "dev")
POD = socket.gethostname()

# Non-sensitive settings come from a ConfigMap, credentials from a Secret.
APP_TITLE = os.getenv("APP_TITLE", "Cats vs Dogs")
THEME_COLOR = os.getenv("THEME_COLOR", "#4f46e5")
RETENTION_MINUTES = float(os.getenv("RETENTION_MINUTES", "60"))
DB_HOST = os.getenv("DB_HOST", "not-configured")
DB_USER = os.getenv("DB_USER", "")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")

REQUESTS = Counter("app_requests_total", "HTTP requests", ["endpoint", "status"])
LATENCY = Histogram("app_request_duration_seconds", "Request latency", ["endpoint"])
VOTES = Counter("app_votes_total", "Votes cast", ["animal"])
INFO = Gauge("app_info", "Running version", ["version"])
INFO.labels(VERSION).set(1)

votes = []  # (timestamp, animal) kept in memory per pod
lock = threading.Lock()

PAGE = """<!doctype html><html><head><meta charset="utf-8"><title>{{ title }}</title>
<style>
body{font-family:-apple-system,Helvetica,Arial,sans-serif;background:#f4f4f8;margin:0;text-align:center}
header{background:{{ color }};color:#fff;padding:26px 0}
h1{margin:0;font-size:38px} .sub{opacity:.85;margin-top:6px}
.cards{display:flex;gap:40px;justify-content:center;margin:40px}
form button{font-size:90px;width:220px;height:200px;border:0;border-radius:18px;background:#fff;
box-shadow:0 4px 14px rgba(0,0,0,.12);cursor:pointer}
.count{font-size:26px;margin-top:12px;font-weight:600}
.bar{width:480px;height:22px;margin:0 auto;border-radius:11px;background:#f59e0b;overflow:hidden}
.bar div{height:100%;background:{{ color }}}
.pct{margin-top:12px;font-size:18px;color:#374151}
footer{margin-top:30px;color:#555;font-size:15px}
code{background:#e5e7eb;padding:2px 6px;border-radius:4px}
</style></head><body>
<header><h1>{{ title }}</h1><div class="sub">Which one do you prefer? Tap to vote!</div></header>
<div class="cards">
 <form method="post" action="/vote/cat"><button>🐱</button><div class="count">Cats: {{ cats }}</div></form>
 <form method="post" action="/vote/dog"><button>🐶</button><div class="count">Dogs: {{ dogs }}</div></form>
</div>
<div class="bar"><div style="width:{{ pct }}%"></div></div>
<div class="pct">{{ pct }}% cats &middot; {{ 100 - pct }}% dogs &middot; {{ cats + dogs }} votes on this pod</div>
<footer>version <code>{{ version }}</code> &middot; served by pod <code>{{ pod }}</code></footer>
</body></html>"""


def tally():
    with lock:
        cats = sum(1 for _, a in votes if a == "cat")
        return cats, len(votes) - cats


@app.before_request
def start_timer():
    request.start = time.time()


@app.after_request
def record(response):
    if request.path not in ("/metrics", "/health"):
        endpoint = request.url_rule.rule if request.url_rule else "unknown"
        REQUESTS.labels(endpoint, str(response.status_code)).inc()
        LATENCY.labels(endpoint).observe(time.time() - request.start)
    return response


@app.route("/")
def index():
    cats, dogs = tally()
    pct = round(100 * cats / (cats + dogs)) if cats + dogs else 50
    return render_template_string(PAGE, title=APP_TITLE, color=THEME_COLOR, cats=cats,
                                  dogs=dogs, pct=pct, version=VERSION, pod=POD)


@app.route("/vote/<animal>", methods=["POST"])
def vote(animal):
    if animal not in ("cat", "dog"):
        return jsonify(error="vote for cat or dog"), 400
    with lock:
        votes.append((time.time(), animal))
    VOTES.labels(animal).inc()
    if request.accept_mimetypes.accept_html and not request.is_json:
        return index()
    cats, dogs = tally()
    return jsonify(voted=animal, cats=cats, dogs=dogs, pod=POD), 201


@app.route("/api/results")
def results():
    cats, dogs = tally()
    return jsonify(cats=cats, dogs=dogs, version=VERSION, pod=POD)


@app.route("/api/maintenance/cleanup", methods=["POST"])
def cleanup():
    """Remove votes older than RETENTION_MINUTES (called by the CronJob)."""
    cutoff = time.time() - RETENTION_MINUTES * 60
    with lock:
        before = len(votes)
        votes[:] = [v for v in votes if v[0] >= cutoff]
        removed = before - len(votes)
    return jsonify(removed=removed, remaining=len(votes), retention_minutes=RETENTION_MINUTES, pod=POD)


@app.route("/config")
def config():
    """Shows where the settings came from. The password itself is never returned."""
    return jsonify(app_title=APP_TITLE, theme_color=THEME_COLOR, retention_minutes=RETENTION_MINUTES,
                   db_host=DB_HOST, db_user=DB_USER,
                   db_password="set (%d characters, hidden)" % len(DB_PASSWORD) if DB_PASSWORD else "not set")


@app.route("/stress")
def stress():
    """Burn CPU for a few seconds to simulate a traffic spike."""
    seconds = min(float(request.args.get("seconds", 60)), 300)

    def burn():
        end = time.time() + seconds
        while time.time() < end:
            sum(i * i for i in range(10000))

    for _ in range(2):
        threading.Thread(target=burn, daemon=True).start()
    return jsonify(stress_seconds=seconds, pod=POD)


@app.route("/health")
def health():
    return jsonify(status="ok", version=VERSION)


@app.route("/metrics")
def metrics():
    return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}
