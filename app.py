# -*- coding: utf-8 -*-
# خادم Flask لـ PythonAnywhere: مزامنة البيانات + حسابات المدير والعمال
import os, re, json, time, sqlite3, secrets
from flask import Flask, request, jsonify, send_file, make_response, g
from werkzeug.security import generate_password_hash, check_password_hash
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired

BASE = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE, "station.db")

# ⚠️ حساب المدير الأول (يُنشأ مرة واحدة عند أول تشغيل). غيّر كلمة المرور من داخل البرنامج بعد الدخول.
ADMIN_USER = "admin"
ADMIN_PASSWORD = "ChangeMe-123"
ADMIN_NAME = "المدير"

WORKER_WRITE = {"idx", "sal", "exp", "pay", "meta"}   # ما يستطيع العامل كتابته
WORKER_HIDDEN = {"pur", "tr"}                           # ما لا يراه العامل
ALL_COLL = {"idx", "sal", "pur", "exp", "pay", "tr", "meta"}

app = Flask(__name__)


def secret():
    p = os.path.join(BASE, "secret.key")
    if not os.path.exists(p):
        with open(p, "w") as f:
            f.write(secrets.token_hex(32))
    return open(p).read().strip()


SER = URLSafeTimedSerializer(secret())


def db():
    c = sqlite3.connect(DB_PATH)
    c.execute("CREATE TABLE IF NOT EXISTS docs (path TEXT PRIMARY KEY, body TEXT NOT NULL)")
    c.execute("CREATE TABLE IF NOT EXISTS users (username TEXT PRIMARY KEY, name TEXT NOT NULL, "
              "pw TEXT NOT NULL, role TEXT NOT NULL)")
    if c.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0:
        c.execute("INSERT INTO users VALUES (?,?,?,?)",
                  (ADMIN_USER, ADMIN_NAME, generate_password_hash(ADMIN_PASSWORD), "admin"))
        c.commit()
    return c


def clean_name(n):
    return re.sub(r"[<>&\"'`\\]", "", str(n or "")).strip()[:40]


@app.after_request
def cors(r):
    r.headers["Access-Control-Allow-Origin"] = "*"
    r.headers["Access-Control-Allow-Headers"] = "Authorization, Content-Type"
    r.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS"
    return r


def err(msg, code):
    return jsonify(error=msg), code


@app.before_request
def guard():
    if request.method == "OPTIONS":
        return make_response("", 204)
    if not request.path.startswith("/api/") or request.path == "/api/login":
        return
    h = request.headers.get("Authorization", "")
    if not h.startswith("Bearer "):
        return err("غير مصرّح", 401)
    try:
        u = SER.loads(h[7:], max_age=60 * 60 * 24 * 30)["u"]
    except (BadSignature, SignatureExpired):
        return err("انتهت الجلسة", 401)
    with db() as c:
        row = c.execute("SELECT username,name,role FROM users WHERE username=?", (u,)).fetchone()
    if not row:
        return err("المستخدم غير موجود", 401)
    g.user = {"username": row[0], "name": row[1], "role": row[2]}


def admin_only():
    if g.user["role"] != "admin":
        return err("للمدير فقط", 403)


@app.route("/")
def index():
    return send_file(os.path.join(BASE, "station.html"))


# ---------- الحسابات ----------
@app.route("/api/login", methods=["POST"])
def login():
    b = request.get_json(force=True, silent=True) or {}
    u = str(b.get("username", "")).strip().lower()
    with db() as c:
        row = c.execute("SELECT username,name,pw,role FROM users WHERE username=?", (u,)).fetchone()
    if not row or not check_password_hash(row[2], str(b.get("password", ""))):
        time.sleep(0.6)
        return err("اسم المستخدم أو كلمة المرور غير صحيحة", 401)
    user = {"username": row[0], "u": row[0], "name": row[1], "role": row[3]}
    return jsonify(token=SER.dumps({"u": row[0]}), user=user)


@app.route("/api/me")
def me():
    return jsonify(user=g.user)


@app.route("/api/password", methods=["POST"])
def change_pw():
    b = request.get_json(force=True, silent=True) or {}
    new = str(b.get("new", ""))
    if len(new) < 4:
        return err("كلمة المرور الجديدة قصيرة (4 أحرف على الأقل)", 400)
    with db() as c:
        pw = c.execute("SELECT pw FROM users WHERE username=?", (g.user["username"],)).fetchone()[0]
        if not check_password_hash(pw, str(b.get("old", ""))):
            return err("كلمة المرور الحالية غير صحيحة", 400)
        c.execute("UPDATE users SET pw=? WHERE username=?", (generate_password_hash(new), g.user["username"]))
    return jsonify(ok=True)


@app.route("/api/users", methods=["GET"])
def list_users():
    x = admin_only()
    if x:
        return x
    with db() as c:
        rows = c.execute("SELECT username,name,role FROM users ORDER BY role, username").fetchall()
    return jsonify(users=[{"username": a, "name": n, "role": r} for a, n, r in rows])


@app.route("/api/users", methods=["POST"])
def add_user():
    x = admin_only()
    if x:
        return x
    b = request.get_json(force=True, silent=True) or {}
    u = str(b.get("username", "")).strip().lower()
    name = clean_name(b.get("name"))
    role = b.get("role") if b.get("role") in ("admin", "worker") else "worker"
    if not re.fullmatch(r"[a-z0-9_.-]{3,30}", u):
        return err("اسم المستخدم: 3 إلى 30 حرفاً إنجليزياً أو أرقاماً", 400)
    if not name:
        return err("أدخل الاسم الظاهر", 400)
    if len(str(b.get("password", ""))) < 4:
        return err("كلمة المرور قصيرة (4 أحرف على الأقل)", 400)
    with db() as c:
        if c.execute("SELECT 1 FROM users WHERE username=?", (u,)).fetchone():
            return err("اسم المستخدم موجود مسبقاً", 400)
        c.execute("INSERT INTO users VALUES (?,?,?,?)",
                  (u, name, generate_password_hash(str(b["password"])), role))
    return jsonify(ok=True)


def admins_left(c, excluding):
    return c.execute("SELECT COUNT(*) FROM users WHERE role='admin' AND username<>?", (excluding,)).fetchone()[0]


@app.route("/api/users/<u>", methods=["PUT"])
def edit_user(u):
    x = admin_only()
    if x:
        return x
    b = request.get_json(force=True, silent=True) or {}
    with db() as c:
        row = c.execute("SELECT role FROM users WHERE username=?", (u,)).fetchone()
        if not row:
            return err("غير موجود", 404)
        if "password" in b:
            if len(str(b["password"])) < 4:
                return err("كلمة المرور قصيرة (4 أحرف على الأقل)", 400)
            c.execute("UPDATE users SET pw=? WHERE username=?", (generate_password_hash(str(b["password"])), u))
        if "name" in b and clean_name(b["name"]):
            c.execute("UPDATE users SET name=? WHERE username=?", (clean_name(b["name"]), u))
        if b.get("role") in ("admin", "worker"):
            if row[0] == "admin" and b["role"] != "admin" and admins_left(c, u) == 0:
                return err("لا يمكن إزالة آخر مدير", 400)
            c.execute("UPDATE users SET role=? WHERE username=?", (b["role"], u))
    return jsonify(ok=True)


@app.route("/api/users/<u>", methods=["DELETE"])
def del_user(u):
    x = admin_only()
    if x:
        return x
    if u == g.user["username"]:
        return err("لا يمكنك حذف حسابك", 400)
    with db() as c:
        row = c.execute("SELECT role FROM users WHERE username=?", (u,)).fetchone()
        if row and row[0] == "admin" and admins_left(c, u) == 0:
            return err("لا يمكن حذف آخر مدير", 400)
        c.execute("DELETE FROM users WHERE username=?", (u,))
    return jsonify(ok=True)


# ---------- البيانات ----------
def coll_of(p):
    return p.split("/")[0]


@app.route("/api/all")
def all_docs():
    with db() as c:
        rows = c.execute("SELECT path, body FROM docs").fetchall()
    worker = g.user["role"] != "admin"
    return jsonify(docs={p: json.loads(b) for p, b in rows if not (worker and coll_of(p) in WORKER_HIDDEN)})


@app.route("/api/doc/<path:p>", methods=["PUT"])
def put_doc(p):
    col = coll_of(p)
    if col not in ALL_COLL:
        return err("مسار غير معروف", 400)
    body = request.get_json(force=True, silent=True)
    if not isinstance(body, dict):
        return err("بيانات غير صالحة", 400)
    worker = g.user["role"] != "admin"
    with db() as c:
        cur = c.execute("SELECT body FROM docs WHERE path=?", (p,)).fetchone()
        cur = json.loads(cur[0]) if cur else None
        if worker:
            if col not in WORKER_WRITE:
                return err("ليست لديك صلاحية", 403)
            if col == "meta":
                cur = cur or {}
                body = dict(cur, n=max(cur.get("n", 0), body.get("n", 0) or 0),
                            nt=max(cur.get("nt", 0), body.get("nt", 0) or 0))
            else:
                old = (cur or {}).get("rows", [])
                new = [r for r in body.get("rows", []) if isinstance(r, dict) and "id" in r]
                old_ids = {r.get("id") for r in old}
                new_ids = {r["id"] for r in new}
                added = []
                for r in new:
                    if r["id"] not in old_ids:
                        r["w"] = g.user["name"]
                        r["wu"] = g.user["username"]
                        added.append(r)
                keep = old
                if col == "idx":   # تصحيح مؤشر نفس اليوم والمضخة يستبدل القيد القديم
                    gone = old_ids - new_ids
                    keep = [r for r in old if not (r.get("id") in gone and any(
                        a.get("p") == r.get("p") and a.get("d") == r.get("d") for a in added))]
                body = {"rows": keep + added}
        c.execute("INSERT OR REPLACE INTO docs(path, body) VALUES (?, ?)", (p, json.dumps(body, ensure_ascii=False)))
    return jsonify(ok=True)


@app.route("/api/doc/<path:p>", methods=["DELETE"])
def del_doc(p):
    if g.user["role"] != "admin":
        return err("الحذف للمدير فقط", 403)
    with db() as c:
        c.execute("DELETE FROM docs WHERE path = ?", (p,))
    return jsonify(ok=True)


if __name__ == "__main__":
    app.run(port=5000, debug=True)
