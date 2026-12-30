import re
import secrets
import sqlite3
import sys
from datetime import timedelta
from functools import wraps
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import joblib
from flask import Flask, jsonify, redirect, request, session
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.exceptions import HTTPException
from backend.advice import UNSURE, guide
from database import db

# The frontend is served by Flask (same origin), so CORS is not needed
app = Flask(__name__, static_folder=str(ROOT / "frontend"), static_url_path="/static")
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024
model = joblib.load(ROOT / "models" / "needbridge_model.joblib")
db.init()

key_file = ROOT / "database" / "secret.key"
if not key_file.exists():
    key_file.write_text(secrets.token_hex(32))
app.secret_key = key_file.read_text()
app.config.update(SESSION_COOKIE_SAMESITE="Lax", PERMANENT_SESSION_LIFETIME=timedelta(days=30))

def current_user():
    rows = db.run("SELECT id,name,email FROM users WHERE id=?", (session.get("uid"),))
    return rows[0] if rows else None

def login_required(view):
    @wraps(view)
    def wrapper():
        if current_user():
            return view()
        return (redirect("/login") if request.path == "/dashboard" else error("Please log in.", 401))
    return wrapper

def error(message, code):
    return jsonify(error=message), code

@app.errorhandler(Exception)
def handle(e):
    if isinstance(e, HTTPException):
        return error(e.description, e.code)
    app.logger.exception(e)
    return error("Something went wrong on the server.", 500)

@app.get("/")
def home():
    return redirect("/dashboard" if current_user() else "/login")

@app.get("/login")
@app.get("/register")
def auth_page():
    return redirect("/dashboard") if current_user() else app.send_static_file("auth.html")

@app.get("/dashboard")
@login_required
def dashboard():
    return app.send_static_file("dashboard.html")

def sign_in(uid, remember):
    session.clear()
    session["uid"] = uid
    session.permanent = remember

@app.post("/api/register")
def register():
    d = request.get_json(silent=True) or {}
    name, email, pw, confirm = (str(d.get(k, "")) for k in ("name", "email", "password", "confirm"))
    name, email = name.strip(), email.strip().lower()
    if len(name) < 2:
        return error("Enter your full name.", 400)
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        return error("Enter a valid email address.", 400)
    if len(pw) < 8:
        return error("Password needs at least 8 characters.", 400)
    if pw != confirm:
        return error("Passwords do not match.", 400)
    try:
        db.run("INSERT INTO users(name,email,password) VALUES(?,?,?)", (name, email, generate_password_hash(pw)))
    except sqlite3.IntegrityError:
        return error("That email is already registered.", 409)
    return jsonify(message="Account created. Please log in."), 201

@app.post("/api/login")
def login():
    d = request.get_json(silent=True) or {}
    rows = db.run("SELECT * FROM users WHERE email=?", (str(d.get("email", "")).strip().lower(),))
    if not rows or not check_password_hash(rows[0]["password"], str(d.get("password", ""))):
        return error("Wrong email or password.", 401)
    sign_in(rows[0]["id"], bool(d.get("remember")))
    return jsonify(message="Logged in.")

@app.post("/api/logout")
def logout():
    session.clear()
    return jsonify(message="Logged out.")

@app.get("/api/me")
@login_required
def me():
    return jsonify(current_user())

@app.post("/analyze")
@login_required
def analyze():
    data = request.get_json(silent=True)
    text = data.get("text") if isinstance(data, dict) else None
    if not isinstance(text, str):
        return error('Send JSON like {"text": "your problem"}.', 400)
    text = text.strip()
    if len(text) < 8 or not any(c.isalpha() for c in text):
        return error("Please describe your problem in a few words.", 400)
    if len(text) > 1000:
        return error("Please keep it under 1000 characters.", 400)

    probs = model.predict_proba([text])[0]
    i = probs.argmax()
    category, confidence = str(model.classes_[i]), round(float(probs[i]), 2)
    crisis = guide("healthcare_services", text)
    if re.search(r"suicid|kill myself|want to die|self harm", text.lower()):
        category, info = "healthcare_services", crisis  # safety comes before the model
    elif confidence < 0.35:
        category, info = "unsure", UNSURE
    else:
        info = guide(category, text)
    result = dict(category=category, category_label=info["label"], confidence=confidence,
                  recommendation=info["recommendation"], next_steps=info["steps"], department=info["department"])
    db.add(session["uid"], text, result)
    return jsonify(result)

@app.get("/history")
@login_required
def history():
    return jsonify(db.history(session["uid"]))

@app.delete("/history")
@login_required
def clear_history():
    db.clear(session["uid"])
    return jsonify(message="History cleared.")

if __name__ == "__main__":
    app.run(port=5000)
