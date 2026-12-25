from datetime import date
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from sqlalchemy import extract
from finance_coach.extensions import db
from finance_coach.models import Budget, Transaction
from finance_coach.routes import login_required
from finance_coach.services.finance_math import to_decimal, calculate_monthly_summary, evaluate_budgets

budgets_bp = Blueprint("budgets", __name__, url_prefix="/budgets")


@budgets_bp.route("/", methods=["GET", "POST"])
@login_required
def index():
    uid = session["user_id"]
    month_key = request.values.get("month") or date.today().strftime("%Y-%m")

    if request.method == "POST":
        category = request.form.get("category", "").strip()
        limit_raw = request.form.get("limit_amount", "").strip()
        try:
            if not category:
                raise ValueError("Category is required.")
            limit_amount = to_decimal(limit_raw)
            if limit_amount <= 0:
                raise ValueError("Budget limit must be greater than zero.")
        except ValueError as err:
            flash(str(err), "error")
            return redirect(url_for("budgets.index", month=month_key))

        existing = Budget.query.filter_by(user_id=uid, category=category, month=month_key).first()
        if existing:
            existing.limit_amount = limit_amount
            flash(f"Updated {category} budget for {month_key}.", "success")
        else:
            db.session.add(Budget(user_id=uid, category=category, month=month_key, limit_amount=limit_amount))
            flash(f"Saved {category} budget for {month_key}.", "success")
        db.session.commit()
        return redirect(url_for("budgets.index", month=month_key))

    y, m = map(int, month_key.split("-"))
    txs = (
        Transaction.query.filter_by(user_id=uid)
        .filter(extract("year", Transaction.tx_date) == y)
        .filter(extract("month", Transaction.tx_date) == m)
        .all()
    )
    summary = calculate_monthly_summary(txs)
    budgets = Budget.query.filter_by(user_id=uid, month=month_key).order_by(Budget.category.asc()).all()
    budget_statuses = evaluate_budgets(budgets, summary["category_totals"])

    return render_template("app/budgets.html", month_key=month_key, budget_statuses=budget_statuses)


@budgets_bp.route("/<int:budget_id>/delete", methods=["POST"])
@login_required
def delete(budget_id):
    uid = session["user_id"]
    b = Budget.query.filter_by(id=budget_id, user_id=uid).first_or_404()
    month_key = b.month
    db.session.delete(b)
    db.session.commit()
    flash("Budget removed.", "info")
    return redirect(url_for("budgets.index", month=month_key))
