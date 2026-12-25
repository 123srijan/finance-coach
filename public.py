from flask import Blueprint, render_template, session, redirect, request

public_bp = Blueprint("public", __name__)


@public_bp.route("/")
def index():
    return render_template("public/index.html")


@public_bp.route("/privacy")
def privacy():
    return render_template("public/privacy.html")


@public_bp.route("/set-language/<lang>")
def set_language(lang):
    if lang in ("en", "hi"):
        session["lang"] = lang
    return redirect(request.referrer or "/")
