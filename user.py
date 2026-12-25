from datetime import datetime, timezone
from werkzeug.security import generate_password_hash, check_password_hash
from finance_coach.extensions import db


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=True)
    google_sub = db.Column(db.String(255), unique=True, nullable=True, index=True)
    theme = db.Column(db.String(20), nullable=False, default="system")
    language = db.Column(db.String(10), nullable=False, default="en")
    currency = db.Column(db.String(10), nullable=False, default="INR")
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    transactions = db.relationship("Transaction", backref="user", lazy=True, cascade="all, delete-orphan")
    budgets = db.relationship("Budget", backref="user", lazy=True, cascade="all, delete-orphan")
    goals = db.relationship("SavingsGoal", backref="user", lazy=True, cascade="all, delete-orphan")
    recurring_expenses = db.relationship("RecurringExpense", backref="user", lazy=True, cascade="all, delete-orphan")

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        if not self.password_hash:
            return False
        return check_password_hash(self.password_hash, password)
