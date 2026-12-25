
import os
import sqlite3
import secrets
import hashlib
import re
from datetime import datetime, timezone
from functools import wraps

from flask import (
    Flask, jsonify, request, render_template,
    redirect, url_for, session, flash
)

from provider import provider_status

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY") or secrets.token_hex(32)

DB_PATH = os.getenv("DATABASE_PATH", "tzr_papa_api.sqlite3")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "")
ENV_API_KEY = os.getenv("API_KEY", "")

REGIONS = {
    "ind": "India",
    "bd": "Bangladesh"
}


def db():
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    return c


def init_db():
    with db() as c:
        c.execute("""
            CREATE TABLE IF NOT EXISTS api_keys (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                label TEXT NOT NULL,
                key_hash TEXT NOT NULL UNIQUE,
                created_at TEXT NOT NULL,
                revoked INTEGER NOT NULL DEFAULT 0
            )
        """)


def digest(key):
    return hashlib.sha256(key.encode()).hexdigest()


def admin_required(fn):
    @wraps(fn)
    def wrapped(*args, **kwargs):
        if not session.get("admin"):
            return redirect(url_for("admin_login", next=request.path))
        return fn(*args, **kwargs)
    return wrapped


def api_key_required(fn):
    @wraps(fn)
    def wrapped(*args, **kwargs):
        supplied = request.headers.get("X-API-Key", "")

        valid = bool(
            ENV_API_KEY and
            secrets.compare_digest(supplied, ENV_API_KEY)
        )

        if supplied and not valid:
            with db() as c:
                row = c.execute(
                    "SELECT id FROM api_keys WHERE key_hash=? AND revoked=0",
                    (digest(supplied),)
                ).fetchone()
                valid = row is not None

        if not valid:
            return jsonify({
                "status": "error",
                "message": "Missing or invalid API key"
            }), 401

        return fn(*args, **kwargs)
    return wrapped


@app.get("/")
def home():
    return jsonify({
        "name": "TZR PAPA API",
        "status": "online",
        "version": "2.1.0",
        "regions": REGIONS,
        "docs": "/docs",
        "health": "/health"
    })


@app.get("/health")
def health():
    return jsonify({"status": "healthy"})


@app.get("/api/status")
def api_status():
    with db() as c:
        count = c.execute(
            "SELECT COUNT(*) n FROM api_keys WHERE revoked=0"
        ).fetchone()["n"]

    return jsonify({
        "status": "online",
        "active_managed_keys": count
    })


@app.get("/api/regions")
def regions():
    return jsonify({
        "status": "success",
        "regions": REGIONS
    })


@app.get("/api/provider/status")
@api_key_required
def provider_check():
    return jsonify({
        "status": "success",
        "provider": provider_status()
    })


@app.get("/api/validate")
@api_key_required
def validate():
    uid = request.args.get("uid", "").strip()
    region = request.args.get("region", "").strip().lower()

    if not re.fullmatch(r"[0-9]{8,12}", uid):
        return jsonify({
            "status": "error",
            "message": "UID must contain 8 to 12 digits"
        }), 400

    if region not in REGIONS:
        return jsonify({
            "status": "error",
            "message": "Supported regions: ind, bd"
        }), 400

    return jsonify({
        "status": "success",
        "uid": uid,
        "region": region,
        "region_name": REGIONS[region],
        "validated": True,
        "note": "Input validation only. No game request was sent."
    })


@app.get("/profile")
@api_key_required
def profile():
    return jsonify({
        "status": "success",
        "message": "API authentication successful",
        "data": None
    })


@app.get("/docs")
def docs():
    return render_template("docs.html")


@app.get("/test")
def tester():
    return render_template("test.html")


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        if not ADMIN_PASSWORD:
            flash("Set ADMIN_PASSWORD in Render environment.", "error")
        elif secrets.compare_digest(
            request.form.get("password", ""),
            ADMIN_PASSWORD
        ):
            session["admin"] = True
            return redirect(
                request.args.get("next") or url_for("admin")
            )
        else:
            flash("Incorrect admin password.", "error")

    return render_template("login.html")


@app.get("/admin")
@admin_required
def admin():
    with db() as c:
        keys = c.execute(
            """SELECT id,label,created_at,revoked
            FROM api_keys ORDER BY id DESC"""
        ).fetchall()

    return render_template("admin.html", keys=keys)


@app.post("/admin/logout")
@admin_required
def logout():
    session.clear()
    return redirect(url_for("admin_login"))


@app.post("/admin/keys")
@admin_required
def create_key():
    label = (
        request.form.get("label") or "Untitled key"
    ).strip()[:80]

    raw = "tzr_" + secrets.token_urlsafe(32)

    with db() as c:
        c.execute(
            """INSERT INTO api_keys(label,key_hash,created_at)
            VALUES(?,?,?)""",
            (
                label,
                digest(raw),
                datetime.now(timezone.utc).isoformat()
            )
        )

    return render_template(
        "key_created.html",
        label=label,
        raw_key=raw
    )


@app.post("/admin/keys/<int:key_id>/revoke")
@admin_required
def revoke(key_id):
    with db() as c:
        c.execute(
            "UPDATE api_keys SET revoked=1 WHERE id=?",
            (key_id,)
        )

    flash("API key revoked.", "success")
    return redirect(url_for("admin"))


@app.post("/admin/keys/<int:key_id>/restore")
@admin_required
def restore(key_id):
    with db() as c:
        c.execute(
            "UPDATE api_keys SET revoked=0 WHERE id=?",
            (key_id,)
        )

    flash("API key restored.", "success")
    return redirect(url_for("admin"))


@app.errorhandler(404)
def not_found(error):
    return jsonify({
        "status": "error",
        "message": "Endpoint not found"
    }), 404


@app.errorhandler(500)
def server_error(error):
    return jsonify({
        "status": "error",
        "message": "Internal server error"
    }), 500


init_db()

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.getenv("PORT", "8000"))
    )
