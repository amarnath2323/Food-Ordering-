from flask import Flask, render_template, request, redirect, session
from werkzeug.security import generate_password_hash, check_password_hash
from database import get_db, create_table

app = Flask(__name__)
app.secret_key = "change-this-secret-key"

create_table()

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]
        action = request.form["action"]

        db = get_db()

        if action == "register":
            name = request.form.get("name", "").strip()
            if not name or len(password) < 8:
                db.close()
                return "Enter your name and a password with at least 8 characters."

            try:
                hashed = generate_password_hash(password)
                db.execute(
                    "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
                    (name, email, hashed)
                )
                db.commit()
                db.close()
                return redirect("/login")
            except Exception:
                db.close()
                return "Registration failed. This email may already be registered."

        user = db.execute(
            "SELECT * FROM users WHERE email = ?", (email,)
        ).fetchone()
        db.close()

        if user and check_password_hash(user["password"], password):
            session["user"] = user["name"]
            return redirect("/")

        return "Invalid email or password."

    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)
