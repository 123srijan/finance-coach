from flask import Blueprint, render_template, request, redirect, url_for, session, flash, current_app
from finance_coach.extensions import db, oauth
from finance_coach.models import User

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if session.get("user_id"):
        return redirect(url_for("dashboard.index"))

    form_data = {}
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        form_data = {"name": name, "email": email}

        if not name or not email or len(password) < 8:
            flash("Enter your name, a valid email, and a password of at least 8 characters.", "error")
            return render_template("auth/register.html", form_data=form_data)

        if User.query.filter_by(email=email).first():
            flash("An account with that email already exists. Please sign in.", "warning")
            return render_template("auth/register.html", form_data=form_data)

        user = User(name=name, email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        session["user_id"] = user.id
        flash("Account created. Welcome to Finance Coach!", "success")
        return redirect(url_for("dashboard.index"))

    return render_template("auth/register.html", form_data=form_data)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if session.get("user_id"):
        return redirect(url_for("dashboard.index"))

    form_data = {}
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        form_data = {"email": email}

        user = User.query.filter_by(email=email).first()
        if not user or not user.check_password(password):
            flash("Invalid email or password.", "error")
            return render_template("auth/login.html", form_data=form_data)

        session["user_id"] = user.id
        session["theme"] = user.theme
        session["lang"] = user.language
        session["currency"] = user.currency
        return redirect(url_for("dashboard.index"))

    return render_template("auth/login.html", form_data=form_data)


@auth_bp.route("/auth/google")
def google_login():
    if not current_app.config.get("GOOGLE_AUTH_ENABLED"):
        flash("Google Sign-In is not configured on this server yet. Please use email and password.", "warning")
        return redirect(url_for("auth.login"))
    redirect_uri = url_for("auth.google_callback", _external=True)
    return oauth.google.authorize_redirect(redirect_uri)


@auth_bp.route("/auth/google/callback")
def google_callback():
    if not current_app.config.get("GOOGLE_AUTH_ENABLED"):
        return redirect(url_for("auth.login"))

    try:
        token = oauth.google.authorize_access_token()
        userinfo = token.get("userinfo")
    except Exception:
        flash("Google Sign-In failed or was cancelled. Please try again.", "error")
        return redirect(url_for("auth.login"))

    if not userinfo or not userinfo.get("email_verified"):
        flash("Your Google account email could not be verified.", "error")
        return redirect(url_for("auth.login"))

    google_sub = userinfo["sub"]
    email = userinfo["email"].strip().lower()
    name = userinfo.get("name") or email.split("@")[0]

    # 1. Existing Google-linked user
    user = User.query.filter_by(google_sub=google_sub).first()
    # 2. Existing email/password user -> link google_sub to preserve all financial records
    if not user:
        user = User.query.filter_by(email=email).first()
        if user:
            user.google_sub = google_sub
            db.session.commit()
    # 3. Brand new user via Google
    if not user:
        user = User(name=name, email=email, google_sub=google_sub, password_hash=None)
        db.session.add(user)
        db.session.commit()

    session["user_id"] = user.id
    session["theme"] = user.theme
    session["lang"] = user.language
    session["currency"] = user.currency
    return redirect(url_for("dashboard.index"))


@auth_bp.route("/logout", methods=["POST"])
def logout():
    session.pop("user_id", None)
    flash("You have been signed out.", "info")
    return redirect(url_for("public.index"))
