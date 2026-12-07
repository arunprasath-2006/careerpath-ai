import os
import json
from flask import Flask, jsonify, request, session, send_from_directory, abort
from werkzeug.security import generate_password_hash, check_password_hash
from database import get_db, DB_PATH
from matching import match_score, missing_skills, strong_skills, clean_levels
import seed

HERE = os.path.dirname(os.path.abspath(__file__))

def find_frontend():
    """Use the first folder that contains index.html or app.html:
    ../frontend, ./frontend, or the same folder as app.py."""
    for folder in (os.path.join(HERE, "..", "frontend"), os.path.join(HERE, "frontend"), HERE):
        if (os.path.exists(os.path.join(folder, "index.html"))
                or os.path.exists(os.path.join(folder, "app.html"))):
            return os.path.abspath(folder)
    return HERE

FRONTEND = find_frontend()

# static_folder=None: Flask will NOT serve every file in the folder.
# Only the safe web files below are served (so nobody can download
# app.py or the database file when the site is online).
app = Flask(__name__, static_folder=None)

app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret-before-going-online")
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax")

ALLOWED_EXTENSIONS = {".html", ".css", ".js", ".png", ".jpg", ".jpeg", ".gif",
                      ".svg", ".ico", ".webp", ".woff", ".woff2"}

if not os.path.exists(DB_PATH):
    seed.run()

def init_accounts():
    """Adds the table that stores each student's saved progress.
    Safe to run every time: it does not touch your careers data."""
    db = get_db()
    db.execute("""CREATE TABLE IF NOT EXISTS user_state
                  (user_id INTEGER PRIMARY KEY REFERENCES users, state_json TEXT NOT NULL)""")
    db.commit()
    db.close()

init_accounts()

def load_careers(field_name=None):
    """Returns {career: {"field":..., "description":..., "required": {skill: importance}}}"""
    db = get_db()
    sql = """SELECT c.name career, f.name field, c.description, s.name skill, cs.importance
             FROM careers c JOIN fields f USING(field_id)
             JOIN career_skills cs USING(career_id) JOIN skills s USING(skill_id)"""
    args = ()
    if field_name:
        sql += " WHERE f.name = ?"
        args = (field_name,)
    out = {}
    for r in db.execute(sql, args):
        c = out.setdefault(r["career"], {"field": r["field"], "description": r["description"], "required": {}})
        c["required"][r["skill"]] = r["importance"]
    db.close()
    return out

print("Looking for web pages in:", FRONTEND)

# ---------- Web pages ----------
@app.get("/")
def home():
    for name in ("index.html", "app.html"):
        if os.path.exists(os.path.join(FRONTEND, name)):
            return send_from_directory(FRONTEND, name)
    return "<h2>No web page found</h2><p>Upload index.html or app.html.</p>", 404

@app.get("/<path:filename>")
def web_files(filename):
    ext = os.path.splitext(filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        abort(404)
    return send_from_directory(FRONTEND, filename)

# ---------- Careers ----------
@app.get("/api/fields")
def fields():
    db = get_db()
    rows = [r["name"] for r in db.execute("SELECT name FROM fields ORDER BY name")]
    db.close()
    return jsonify(rows)

@app.get("/api/careers/<field>")
def careers(field):
    data = load_careers(field)
    if not data:
        return jsonify(error="Unknown field"), 404
    skills = sorted({s for c in data.values() for s in c["required"]})
    return jsonify(careers=data, skills=skills)

@app.post("/api/match")
def match():
    body = request.get_json(silent=True) or {}
    levels = clean_levels(body.get("skills"))
    data = load_careers(body.get("field"))
    if not data:
        return jsonify(error="Unknown field"), 404
    result = []
    for name, c in data.items():
        req = c["required"]
        result.append({"career": name, "score": match_score(req, levels),
                       "strong": strong_skills(req, levels),
                       "improve": missing_skills(req, levels)[:3]})
    result.sort(key=lambda r: -r["score"])
    return jsonify(result)

@app.post("/api/gap")
def gap():
    body = request.get_json(silent=True) or {}
    levels = clean_levels(body.get("skills"))
    career = body.get("career")
    data = load_careers()
    if career not in data:
        return jsonify(error="Unknown career"), 404
    req = data[career]["required"]
    return jsonify(career=career, score=match_score(req, levels), required=req,
                   missing=[{"skill": s, "priority": req[s], "level": levels.get(s, 0)}
                            for s in missing_skills(req, levels)])

# ---------- Accounts ----------
def current_user():
    uid = session.get("user_id")
    if not uid:
        return None
    db = get_db()
    row = db.execute("SELECT user_id, name, email FROM users WHERE user_id = ?", (uid,)).fetchone()
    db.close()
    return row

@app.post("/api/register")
def register():
    b = request.get_json(silent=True) or {}
    name = str(b.get("name", "")).strip()[:60]
    email = str(b.get("email", "")).strip().lower()[:120]
    password = str(b.get("password", ""))
    if "@" not in email or "." not in email:
        return jsonify(error="Please enter a valid email."), 400
    if len(password) < 6:
        return jsonify(error="Password must have at least 6 characters."), 400
    db = get_db()
    if db.execute("SELECT 1 FROM users WHERE email = ?", (email,)).fetchone():
        db.close()
        return jsonify(error="This email is already registered. Please log in."), 409
    cur = db.execute("INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                     (name, email, generate_password_hash(password)))
    db.commit()
    uid = cur.lastrowid
    db.close()
    session["user_id"] = uid
    return jsonify(user={"name": name, "email": email})

@app.post("/api/login")
def login():
    b = request.get_json(silent=True) or {}
    email = str(b.get("email", "")).strip().lower()
    password = str(b.get("password", ""))
    db = get_db()
    row = db.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
    db.close()
    if not row or not check_password_hash(row["password_hash"], password):
        return jsonify(error="Wrong email or password."), 401
    session["user_id"] = row["user_id"]
    return jsonify(user={"name": row["name"], "email": row["email"]})

@app.post("/api/logout")
def logout():
    session.clear()
    return jsonify(ok=True)

@app.get("/api/me")
def me():
    u = current_user()
    return jsonify(user={"name": u["name"], "email": u["email"]} if u else None)

@app.get("/api/progress")
def get_progress():
    u = current_user()
    if not u:
        return jsonify(error="Please log in."), 401
    db = get_db()
    row = db.execute("SELECT state_json FROM user_state WHERE user_id = ?", (u["user_id"],)).fetchone()
    db.close()
    return jsonify(state=json.loads(row["state_json"]) if row else None)

@app.post("/api/progress")
def save_progress():
    u = current_user()
    if not u:
        return jsonify(error="Please log in."), 401
    b = request.get_json(silent=True) or {}
    s = b.get("state")
    if not isinstance(s, dict):
        return jsonify(error="Bad data."), 400
    # keep only the fields we use, and limit the size
    clean = {"name": str(s.get("name", ""))[:60], "field": str(s.get("field", ""))[:60],
             "career": str(s.get("career", ""))[:80],
             "lv": s.get("lv") if isinstance(s.get("lv"), dict) else {},
             "done": s.get("done") if isinstance(s.get("done"), dict) else {},
             "hist": s.get("hist") if isinstance(s.get("hist"), list) else []}
    text = json.dumps(clean)
    if len(text) > 200_000:
        return jsonify(error="Too much data."), 413
    db = get_db()
    db.execute("INSERT INTO user_state (user_id, state_json) VALUES (?, ?) "
               "ON CONFLICT(user_id) DO UPDATE SET state_json = excluded.state_json",
               (u["user_id"], text))
    db.commit()
    db.close()
    return jsonify(ok=True)

if __name__ == "__main__":
    # Debug is OFF by default. For local testing only, you can turn it on
    # by setting the environment variable FLASK_DEBUG=1.
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
