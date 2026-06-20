from flask import Flask, render_template, request, redirect, session, flash, send_from_directory, url_for
from flask_mysqldb import MySQL
from werkzeug.security import generate_password_hash, check_password_hash
from urllib.parse import urlparse
from datetime import datetime, timedelta
from config import *
import random
import string
import qrcode
import os
import re

app = Flask(__name__)

app.secret_key = SECRET_KEY

app.config["MYSQL_HOST"] = MYSQL_HOST
app.config["MYSQL_USER"] = MYSQL_USER
app.config["MYSQL_PASSWORD"] = MYSQL_PASSWORD
app.config["MYSQL_DB"] = MYSQL_DB

mysql = MySQL(app)

if not os.path.exists("qr_codes"):
    os.makedirs("qr_codes")

# Only letters, numbers, underscore, hyphen allowed in a custom alias
ALIAS_PATTERN = re.compile(r"^[A-Za-z0-9_-]{4,20}$")


# ---------- Helpers ----------

def is_valid_url(url):
    """Basic check that the submitted string is actually a usable http(s) URL."""
    try:
        parsed = urlparse(url)
        return parsed.scheme in ("http", "https") and bool(parsed.netloc)
    except ValueError:
        return False


def generate_short_code():
    characters = string.ascii_letters + string.digits

    while True:
        code = "".join(
            random.choice(characters)
            for _ in range(6)
        )

        cur = mysql.connection.cursor()

        cur.execute(
            "SELECT id FROM urls WHERE short_code=%s",
            (code,)
        )

        existing = cur.fetchone()

        if not existing:
            return code


def login_required_redirect():
    """Returns a redirect to login if user not in session, else None."""
    if "user_id" not in session:
        return redirect("/login")
    return None


# ---------- Routes ----------

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form["username"].strip()
        email = request.form["email"].strip().lower()
        password = request.form["password"]

        if len(username) < 3:
            flash("Username must be at least 3 characters")
            return render_template("register.html")

        if len(password) < 6:
            flash("Password must be at least 6 characters")
            return render_template("register.html")

        cur = mysql.connection.cursor()

        cur.execute(
            "SELECT id FROM users WHERE email=%s",
            (email,)
        )

        if cur.fetchone():
            flash("An account with that email already exists")
            return render_template("register.html")

        hashed_password = generate_password_hash(password)

        cur.execute(
            """
            INSERT INTO users
            (username, email, password)
            VALUES(%s, %s, %s)
            """,
            (username, email, hashed_password)
        )

        mysql.connection.commit()

        flash("Registration Successful. Please login.")

        return redirect("/login")

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"].strip().lower()
        password = request.form["password"]

        cur = mysql.connection.cursor()

        cur.execute(
            "SELECT * FROM users WHERE email=%s",
            (email,)
        )

        user = cur.fetchone()

        if user and check_password_hash(user[3], password):

            session["user_id"] = user[0]
            session["username"] = user[1]

            return redirect("/dashboard")

        flash("Invalid Email or Password")

    return render_template("login.html")


@app.route("/logout")
def logout():

    session.clear()

    return redirect("/login")


@app.route("/dashboard")
def dashboard():

    redirect_response = login_required_redirect()
    if redirect_response:
        return redirect_response

    search = request.args.get("q", "").strip()

    cur = mysql.connection.cursor()

    if search:
        cur.execute(
            """
            SELECT *
            FROM urls
            WHERE user_id=%s
            AND (original_url LIKE %s OR short_code LIKE %s)
            ORDER BY id DESC
            """,
            (session["user_id"], f"%{search}%", f"%{search}%")
        )
    else:
        cur.execute(
            """
            SELECT *
            FROM urls
            WHERE user_id=%s
            ORDER BY id DESC
            """,
            (session["user_id"],)
        )

    urls = cur.fetchall()

    total_count = len(urls)
    active_count = sum(1 for u in urls if u[6])  # is_active column

    return render_template(
        "dashboard.html",
        urls=urls,
        username=session["username"],
        total_count=total_count,
        active_count=active_count,
        search=search,
        base_url=BASE_URL
    )


@app.route("/create-page")
def create_page():

    redirect_response = login_required_redirect()
    if redirect_response:
        return redirect_response

    return render_template("create_url.html")


@app.route("/create", methods=["POST"])
def create_url():

    redirect_response = login_required_redirect()
    if redirect_response:
        return redirect_response

    original_url = request.form["url"].strip()
    custom_alias = request.form.get("custom_alias", "").strip()
    expiry_days = request.form.get("expiry_days", "").strip()

    if not is_valid_url(original_url):
        flash("Please enter a valid URL starting with http:// or https://")
        return redirect("/dashboard")

    cur = mysql.connection.cursor()

    if custom_alias:

        if not ALIAS_PATTERN.match(custom_alias):
            flash("Custom alias must be 4-20 characters: letters, numbers, _ or - only")
            return redirect("/dashboard")

        cur.execute(
            "SELECT id FROM urls WHERE short_code=%s",
            (custom_alias,)
        )

        if cur.fetchone():
            flash("That custom alias is already taken. Try another.")
            return redirect("/dashboard")

        short_code = custom_alias

    else:
        short_code = generate_short_code()

    expires_at = None

    if expiry_days:
        try:
            days = int(expiry_days)
            if days > 0:
                expires_at = datetime.now() + timedelta(days=days)
        except ValueError:
            pass

    qr_path = f"qr_codes/{short_code}.png"

    qr_image = qrcode.make(f"{BASE_URL}/{short_code}")
    qr_image.save(qr_path)

    cur.execute(
        """
        INSERT INTO urls
        (
            user_id,
            original_url,
            short_code,
            clicks,
            qr_code,
            is_active,
            expires_at
        )
        VALUES(%s, %s, %s, %s, %s, %s, %s)
        """,
        (
            session["user_id"],
            original_url,
            short_code,
            0,
            qr_path,
            True,
            expires_at
        )
    )

    mysql.connection.commit()

    flash("Short URL created successfully!")

    return redirect("/dashboard")


@app.route("/toggle/<int:url_id>")
def toggle_url(url_id):

    redirect_response = login_required_redirect()
    if redirect_response:
        return redirect_response

    cur = mysql.connection.cursor()

    # Only allow toggling URLs that belong to the logged-in user
    cur.execute(
        """
        UPDATE urls
        SET is_active = NOT is_active
        WHERE id=%s AND user_id=%s
        """,
        (url_id, session["user_id"])
    )

    mysql.connection.commit()

    return redirect("/dashboard")


@app.route("/delete/<int:url_id>")
def delete_url(url_id):

    redirect_response = login_required_redirect()
    if redirect_response:
        return redirect_response

    cur = mysql.connection.cursor()

    cur.execute(
        "SELECT short_code FROM urls WHERE id=%s AND user_id=%s",
        (url_id, session["user_id"])
    )

    row = cur.fetchone()

    if row:
        short_code = row[0]

        cur.execute(
            "DELETE FROM urls WHERE id=%s AND user_id=%s",
            (url_id, session["user_id"])
        )

        mysql.connection.commit()

        qr_path = f"qr_codes/{short_code}.png"
        if os.path.exists(qr_path):
            os.remove(qr_path)

        flash("URL deleted")

    return redirect("/dashboard")


@app.route("/<short_code>")
def redirect_url(short_code):

    cur = mysql.connection.cursor()

    cur.execute(
        """
        SELECT original_url, is_active, expires_at
        FROM urls
        WHERE short_code=%s
        """,
        (short_code,)
    )

    data = cur.fetchone()

    if not data:
        return render_template("404.html"), 404

    original_url, is_active, expires_at = data

    if not is_active:
        return render_template("404.html", message="This link has been deactivated."), 410

    if expires_at and datetime.now() > expires_at:
        return render_template("404.html", message="This link has expired."), 410

    cur.execute(
        """
        UPDATE urls
        SET clicks = clicks + 1
        WHERE short_code=%s
        """,
        (short_code,)
    )

    mysql.connection.commit()

    return redirect(original_url)


@app.route('/qr_codes/<filename>')
def qr_code_file(filename):
    return send_from_directory('qr_codes', filename)


@app.errorhandler(404)
def page_not_found(e):
    return render_template("404.html"), 404


if __name__ == "__main__":
    app.run(debug=True)
