from datetime import date
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from finance_coach.extensions import db
from finance_coach.models import SavingsGoal
from finance_coach.routes import login_required
from finance_coach.services.finance_math import to_decimal, evaluate_goal

goals_bp = Blueprint("goals", __name__, url_prefix="/goals")


@goals_bp.route("/", methods=["GET", "POST"])
@login_required
def index():
    uid = session["user_id"]
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        target_raw = request.form.get("target_amount", "").strip()
        current_raw = request.form.get("current_amount", "0").strip() or "0"
        date_raw = request.form.get("target_date", "").strip()
        try:
            if not name:
                raise ValueError("Goal name is required.")
            target = to_decimal(target_raw)
            current = to_decimal(current_raw)
            if target <= 0 or current < 0:
                raise ValueError("Enter a positive target and non-negative starting amount.")
            target_date = date.fromisoformat(date_raw) if date_raw else None
        except ValueError as err:
            flash(str(err), "error")
            return redirect(url_for("goals.index"))

        db.session.add(
            SavingsGoal(
                user_id=uid,
                name=name,
                target_amount=target,
                current_amount=current,
                target_date=target_date,
            )
        )
        db.session.commit()
        flash("Savings goal created.", "success")
        return redirect(url_for("goals.index"))

    goals = SavingsGoal.query.filter_by(user_id=uid).order_by(SavingsGoal.id.desc()).all()
    goal_cards = [{"goal": g, **evaluate_goal(g.target_amount, g.current_amount)} for g in goals]
    return render_template("app/goals.html", goal_cards=goal_cards)


@goals_bp.route("/<int:goal_id>/contribute", methods=["POST"])
@login_required
def contribute(goal_id):
    uid = session["user_id"]
    goal = SavingsGoal.query.filter_by(id=goal_id, user_id=uid).first_or_404()
    try:
        amount = to_decimal(request.form.get("amount", "0"))
        if amount <= 0:
            raise ValueError("Contribution must be greater than zero.")
        goal.current_amount = to_decimal(goal.current_amount) + amount
        db.session.commit()
        flash("Goal contribution recorded (kept separate from normal expenses).", "success")
    except ValueError as err:
        flash(str(err), "error")
    return redirect(url_for("goals.index"))


@goals_bp.route("/<int:goal_id>/delete", methods=["POST"])
@login_required
def delete(goal_id):
    uid = session["user_id"]
    goal = SavingsGoal.query.filter_by(id=goal_id, user_id=uid).first_or_404()
    db.session.delete(goal)
    db.session.commit()
    flash("Savings goal deleted.", "info")
    return redirect(url_for("goals.index"))
