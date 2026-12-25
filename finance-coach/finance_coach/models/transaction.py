from datetime import datetime, timezone
from finance_coach.extensions import db


class Transaction(db.Model):
    __tablename__ = "transactions"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    tx_type = db.Column(db.String(20), nullable=False)  # "income" or "expense"
    category = db.Column(db.String(80), nullable=False)
    description = db.Column(db.String(255), nullable=False, default="")
    amount = db.Column(db.Numeric(12, 2), nullable=False)
    tx_date = db.Column(db.Date, nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
