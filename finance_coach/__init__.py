from flask import Flask, session
from finance_coach.config import Config
from finance_coach.extensions import db, oauth
from finance_coach.services.i18n import get_translator, SUPPORTED_LANGUAGES


def create_app(config_class=Config):
    app = Flask(
        __name__,
        template_folder="../templates",
        static_folder="../static",
    )
    app.config.from_object(config_class)

    db.init_app(app)
    oauth.init_app(app)

    google_enabled = bool(
        app.config.get("GOOGLE_CLIENT_ID") and app.config.get("GOOGLE_CLIENT_SECRET")
    )
    app.config["GOOGLE_AUTH_ENABLED"] = google_enabled

    if google_enabled:
        oauth.register(
            name="google",
            client_id=app.config["GOOGLE_CLIENT_ID"],
            client_secret=app.config["GOOGLE_CLIENT_SECRET"],
            server_metadata_url="https://accounts.google.com/.well-known/openid-configuration",
            client_kwargs={"scope": "openid email profile"},
        )

    from finance_coach.models import User, Transaction, Budget, SavingsGoal, RecurringExpense

    with app.app_context():
        db.create_all()

    from finance_coach.routes.public import public_bp
    from finance_coach.routes.auth import auth_bp
    from finance_coach.routes.dashboard import dashboard_bp
    from finance_coach.routes.transactions import transactions_bp
    from finance_coach.routes.budgets import budgets_bp
    from finance_coach.routes.goals import goals_bp
    from finance_coach.routes.recurring import recurring_bp
    from finance_coach.routes.settings import settings_bp

    app.register_blueprint(public_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(transactions_bp)
    app.register_blueprint(budgets_bp)
    app.register_blueprint(goals_bp)
    app.register_blueprint(recurring_bp)
    app.register_blueprint(settings_bp)

    @app.context_processor
    def inject_globals():
        lang = session.get("lang", "en")
        if lang not in SUPPORTED_LANGUAGES:
            lang = "en"
        theme = session.get("theme", "system")
        currency = session.get("currency", "INR")
        t = get_translator(lang)
        user = None
        uid = session.get("user_id")
        if uid:
            user = db.session.get(User, uid)
            if user:
                lang = user.language or lang
                theme = user.theme or theme
                currency = user.currency or currency
                t = get_translator(lang)

        currency_symbols = {"INR": "₹", "USD": "$", "EUR": "€", "GBP": "£"}
        return {
            "t": t,
            "current_lang": lang,
            "current_theme": theme,
            "current_currency": currency,
            "currency_symbol": currency_symbols.get(currency, "₹"),
            "current_user": user,
            "google_auth_enabled": app.config.get("GOOGLE_AUTH_ENABLED", False),
            "ga4_measurement_id": app.config.get("GA4_MEASUREMENT_ID", "G-F8DYQ3PRBH"),
        }

    return app
