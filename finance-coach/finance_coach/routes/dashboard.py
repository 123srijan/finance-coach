from datetime import date
from flask import Blueprint, render_template, request, session
from sqlalchemy import extract
from finance_coach.models import Transaction, Budget, SavingsGoal, RecurringExpense
from finance_coach.routes import login_required
from finance_coach.services.finance_math import (
    calculate_monthly_summary,
    evaluate_budgets,
    evaluate_goal,
)
from finance_coach.services.insights import generate_insights

dashboard_bp = Blueprint("dashboard", __name__)


def _parse_month(month_str: str | None) -> tuple[int, int, str]:
    today = date.today()
    if month_str and len(month_str) == 7 and "-" in month_str:
        try:
            y, m = map(int, month_str.split("-"))
            if 1 <= m <= 12:
                return y, m, f"{y:04d}-{m:02d}"
        except ValueError:
            pass
    return today.year, today.month, f"{today.year:04d}-{today.month:02d}"


def _prev_month(year: int, month: int) -> tuple[int, int, str]:
    if month == 1:
        return year - 1, 12, f"{year - 1:04d}-12"
    return year, month - 1, f"{year:04d}-{month - 1:02d}"


@dashboard_bp.route("/dashboard")
@login_required
def index():
    uid = session["user_id"]
    year, month, month_key = _parse_month(request.args.get("month"))
    py, pm, prev_key = _prev_month(year, month)

    month_txs = (
        Transaction.query.filter_by(user_id=uid)
        .filter(extract("year", Transaction.tx_date) == year)
        .filter(extract("month", Transaction.tx_date) == month)
        .order_by(Transaction.tx_date.desc(), Transaction.id.desc())
        .all()
    )
    prev_txs = (
        Transaction.query.filter_by(user_id=uid)
        .filter(extract("year", Transaction.tx_date) == py)
        .filter(extract("month", Transaction.tx_date) == pm)
        .all()
    )

    summary = calculate_monthly_summary(month_txs)
    prev_summary = calculate_monthly_summary(prev_txs)

    budgets = Budget.query.filter_by(user_id=uid, month=month_key).all()
    budget_statuses = evaluate_budgets(budgets, summary["category_totals"])

    goals = SavingsGoal.query.filter_by(user_id=uid).all()
    goal_cards = [
        {"goal": g, **evaluate_goal(g.target_amount, g.current_amount)}
        for g in goals
    ]

    recurring = (
        RecurringExpense.query.filter_by(user_id=uid)
        .filter((RecurringExpense.last_handled_month != month_key) | (RecurringExpense.last_handled_month.is_(None)))
        .order_by(RecurringExpense.due_day.asc())
        .all()
    )

    insights = generate_insights(month_key, summary, prev_key, prev_summary, budget_statuses)

    chart_data = {
        "month": month_key,
        "income": float(summary["income"]),
        "expenses": float(summary["expenses"]),
        "prevMonth": prev_key,
        "prevIncome": float(prev_summary["income"]),
        "prevExpenses": float(prev_summary["expenses"]),
        "categories": list(summary["category_totals"].keys()),
        "categoryAmounts": [float(v) for v in summary["category_totals"].values()],
    }

    return render_template(
        "app/dashboard.html",
        month_key=month_key,
        prev_key=prev_key,
        summary=summary,
        prev_summary=prev_summary,
        recent_transactions=month_txs[:6],
        budget_statuses=budget_statuses,
        goal_cards=goal_cards,
        recurring_reminders=recurring,
        insights=insights,
        chart_data=chart_data,
        is_empty=len(month_txs) == 0 and len(budgets) == 0 and len(goals) == 0,
    )
