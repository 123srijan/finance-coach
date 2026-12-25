from datetime import date
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from finance_coach.extensions import db
from finance_coach.models import RecurringExpense, Transaction
from finance_coach.routes import login_required
from finance_coach.services.finance_math import to_decimal

recurring_bp = Blueprint("recurring", __name__, url_prefix="/recurring")


@recurring_bp.route("/", methods=["GET", "POST"])
@login_required
def index():
    uid = session["user_id"]
    current_month = date.today().strftime("%Y-%m")

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        category = request.form.get("category", "Utilities").strip()
        amount_raw = request.form.get("amount", "").strip()
        due_day_raw = request.form.get("due_day", "1").strip()
        try:
            if not title:
                raise ValueError("Title is required.")
            amount = to_decimal(amount_raw)
            due_day = int(due_day_raw)
            if amount <= 0 or not (1 <= due_day <= 28):
                raise ValueError("Enter a positive amount and due day between 1 and 28.")
        except ValueError as err:
            flash(str(err), "error")
            return redirect(url_for("recurring.index"))

        db.session.add(
            RecurringExpense(
                user_id=uid,
                title=title,
                category=category,
                amount=amount,
                due_day=due_day,
            )
        )
        db.session.commit()
        flash("Recurring reminder added.", "success")
        return redirect(url_for("recurring.index"))

    items = RecurringExpense.query.filter_by(user_id=uid).order_by(RecurringExpense.due_day.asc()).all()
    return render_template("app/recurring.html", items=items, current_month=current_month)


@recurring_bp.route("/<int:item_id>/confirm", methods=["POST"])
@login_required
def confirm(item_id):
    uid = session["user_id"]
    item = RecurringExpense.query.filter_by(id=item_id, user_id=uid).first_or_404()
    current_month = date.today().strftime("%Y-%m")
    if item.last_handled_month == current_month:
        flash("Already confirmed or dismissed for this month.", "info")
        return redirect(url_for("recurring.index"))

    today = date.today()
    tx = Transaction(
        user_id=uid,
        tx_type="expense",
        category=item.category,
        description=f"{item.title} (Recurring)",
        amount=item.amount,
        tx_date=date(today.year, today.month, min(item.due_day, 28)),
    )
    item.last_handled_month = current_month
    db.session.add(tx)
    db.session.commit()
    flash("Recurring expense logged to transactions.", "success")
    return redirect(url_for("recurring.index"))


@recurring_bp.route("/<int:item_id>/dismiss", methods=["POST"])
@login_required
def dismiss(item_id):
    uid = session["user_id"]
    item = RecurringExpense.query.filter_by(id=item_id, user_id=uid).first_or_404()
    item.last_handled_month = date.today().strftime("%Y-%m")
    db.session.commit()
    flash("Reminder dismissed for this month.", "info")
    return redirect(url_for("recurring.index"))
