from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from finance_coach.extensions import db
from finance_coach.models import User
from finance_coach.routes import login_required

settings_bp = Blueprint("settings", __name__, url_prefix="/settings")

VALID_THEMES = ("light", "dark", "bright", "dim", "system")
VALID_LANGUAGES = ("en", "hi")
VALID_CURRENCIES = ("INR", "USD", "EUR", "GBP")


@settings_bp.route("/", methods=["GET", "POST"])
@login_required
def index():
    uid = session["user_id"]
    user = db.session.get(User, uid)

    if request.method == "POST":
        theme = request.form.get("theme", "system")
        language = request.form.get("language", "en")
        currency = request.form.get("currency", "INR")

        if theme in VALID_THEMES:
            user.theme = theme
            session["theme"] = theme
        if language in VALID_LANGUAGES:
            user.language = language
            session["lang"] = language
        if currency in VALID_CURRENCIES:
            # Display preference only; never mutates historical stored amounts
            user.currency = currency
            session["currency"] = currency

        db.session.commit()
        flash("Settings saved.", "success")
        return redirect(url_for("settings.index"))

    return render_template("app/settings.html", user=user)
