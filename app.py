import os
import secrets
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from flask import Flask, request, session, redirect, render_template, g

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
API_KEY = os.environ.get("API_KEY", "")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD") or secrets.token_urlsafe(12)
DATABASE = "minishop.db"


def get_db():
    db = getattr(g, "_database", None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
    return db


def init_db():
    db = sqlite3.connect(DATABASE)
    db.executescript("""
    CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, username TEXT, password TEXT, role TEXT);
    CREATE TABLE IF NOT EXISTS orders(id INTEGER PRIMARY KEY, user_id INTEGER, item TEXT, total REAL);
    CREATE TABLE IF NOT EXISTS comments(id INTEGER PRIMARY KEY, author TEXT, body TEXT);
    """)
    if not db.execute("SELECT 1 FROM users").fetchone():
        db.execute("INSERT INTO users(username,password,role) VALUES('admin',?, 'admin')", (generate_password_hash(ADMIN_PASSWORD),))
        db.execute("INSERT INTO users(username,password,role) VALUES('alice',?, 'user')", (generate_password_hash("alice123"),))
        db.execute("INSERT INTO users(username,password,role) VALUES('bob',?, 'user')", (generate_password_hash("bob123"),))
        db.execute("INSERT INTO orders(user_id,item,total) VALUES(2,'Laptop',999.0)")
        db.execute("INSERT INTO orders(user_id,item,total) VALUES(3,'Teclado',45.5)")
        db.commit()
    db.close()


def admin_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if session.get("role") != "admin":
            return "Forbidden", 403
        return f(*args, **kwargs)
    return wrapper


@app.route("/")
def index():
    return render_template("index.html", user=session.get("user"))


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = generate_password_hash(request.form["password"])
        db = get_db()
        db.execute("INSERT INTO users(username,password,role) VALUES(?,?,'user')", (username, password))
        db.commit()
        return redirect("/login")
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        user = get_db().execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
        if user and check_password_hash(user["password"], password):
            session["user"] = user["username"]
            session["user_id"] = user["id"]
            session["role"] = user["role"]
            return redirect("/")
        return "Login incorrecto"
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


@app.route("/orders/<int:order_id>")
def order(order_id):
    if "user_id" not in session:
        return redirect("/login")
    row = get_db().execute("SELECT * FROM orders WHERE id=? AND user_id=?", (order_id, session["user_id"])).fetchone()
    return render_template("order.html", order=row)


@app.route("/search")
def search():
    q = request.args.get("q", "")
    items = get_db().execute("SELECT * FROM orders WHERE item LIKE ?", (f"%{q}%",)).fetchall()
    return render_template("search.html", q=q, items=items)


@app.route("/comments", methods=["GET", "POST"])
def comments():
    db = get_db()
    if request.method == "POST":
        db.execute("INSERT INTO comments(author,body) VALUES(?,?)", (session.get("user", "anon"), request.form["body"]))
        db.commit()
    rows = db.execute("SELECT * FROM comments").fetchall()
    return render_template("comments.html", comments=rows)


@app.route("/admin")
@admin_required
def admin():
    users = get_db().execute("SELECT * FROM users").fetchall()
    return render_template("admin.html", users=users)


@app.route("/admin/delete/<int:user_id>", methods=["POST"])
@admin_required
def delete_user(user_id):
    db = get_db()
    db.execute("DELETE FROM users WHERE id=?", (user_id,))
    db.commit()
    return redirect("/admin")


if __name__ == "__main__":
    init_db()
    app.run(host=os.environ.get("APP_HOST", "127.0.0.1"), port=5000, debug=False)
