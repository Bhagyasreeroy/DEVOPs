"""Bookstore web application for the CIA1-Repeat Kubernetes lab."""
import os
import socket
import time
from flask import Flask, jsonify

app = Flask(__name__)

APP_MODE = os.environ.get("APP_MODE", "development")
WELCOME_MESSAGE = os.environ.get("WELCOME_MESSAGE", "Welcome to the Bookstore")
DB_HOST = os.environ.get("DB_HOST", "not configured")
DB_PASSWORD = os.environ.get("DB_PASSWORD", "")
VERSION = os.environ.get("APP_VERSION", "dev")

BOOKS = [
    {"id": 1, "title": "The Pragmatic Programmer", "author": "Hunt and Thomas", "price": 899.0, "stock": 12},
    {"id": 2, "title": "Clean Code", "author": "Robert C. Martin", "price": 749.0, "stock": 3},
    {"id": 3, "title": "Kubernetes in Action", "author": "Marko Luksa", "price": 1299.0, "stock": 7},
    {"id": 4, "title": "The Phoenix Project", "author": "Gene Kim", "price": 599.0, "stock": 15},
    {"id": 5, "title": "Site Reliability Engineering", "author": "Betsy Beyer", "price": 1099.0, "stock": 4},
]
CARTS = {}  # session id -> last activity time, cleaned by the housekeeping CronJob


def password_status():
    return f"set ({len(DB_PASSWORD)} characters, hidden)" if DB_PASSWORD else "not set"


@app.get("/")
def index():
    rows = "".join(
        f"<tr><td>{b['title']}</td><td>{b['author']}</td><td>Rs {b['price']:.0f}</td><td>{b['stock']}</td></tr>"
        for b in BOOKS
    )
    return f"""<!doctype html><html><head><title>Bookstore</title><style>
body{{font-family:Arial,sans-serif;background:#f8fafc;margin:0}}
header{{background:#1e3a8a;color:#fff;padding:22px 40px}} h1{{margin:0}}
main{{padding:24px 40px}} table{{border-collapse:collapse;width:100%;background:#fff}}
th,td{{border:1px solid #e2e8f0;padding:8px 12px;text-align:left}} th{{background:#e0e7ff}}
.tag{{display:inline-block;background:#dbeafe;color:#1e3a8a;padding:3px 10px;border-radius:12px;margin-right:8px}}
footer{{color:#64748b;padding:0 40px 20px;font-size:13px}}
</style></head><body><header><h1>Online Bookstore</h1><p>{WELCOME_MESSAGE}</p></header>
<main><p><span class="tag">mode: {APP_MODE}</span><span class="tag">database: {DB_HOST}</span>
<span class="tag">db password: {password_status()}</span></p>
<table><tr><th>Title</th><th>Author</th><th>Price</th><th>Stock</th></tr>{rows}</table></main>
<footer>version {VERSION} &middot; served by pod {socket.gethostname()}</footer></body></html>"""


@app.get("/api/books")
def books():
    return jsonify(BOOKS)


@app.get("/config")
def config():
    return jsonify(app_mode=APP_MODE, welcome_message=WELCOME_MESSAGE, db_host=DB_HOST,
                   db_password=password_status(), pod=socket.gethostname())


@app.post("/api/cart/<session>")
def touch_cart(session):
    CARTS[session] = time.time()
    return jsonify(session=session, carts=len(CARTS))


@app.post("/api/housekeeping")
def housekeeping():
    cutoff = time.time() - 600
    stale = [s for s, t in CARTS.items() if t < cutoff]
    for s in stale:
        del CARTS[s]
    return jsonify(pod=socket.gethostname(), removed_stale_carts=len(stale), active_carts=len(CARTS))


@app.get("/health")
def health():
    return jsonify(status="ok", version=VERSION, mode=APP_MODE)
