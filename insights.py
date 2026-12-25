from decimal import Decimal


def generate_insights(
    current_month: str,
    current_summary: dict,
    previous_month: str,
    previous_summary: dict,
    budget_statuses: list[dict],
) -> list[dict]:
    insights: list[dict] = []

    cur_exp = current_summary["expenses"]
    prev_exp = previous_summary["expenses"]
    if prev_exp > Decimal("0.00") and cur_exp > Decimal("0.00"):
        diff = cur_exp - prev_exp
        pct = ((abs(diff) / prev_exp) * Decimal("100")).quantize(Decimal("0.1"))
        if diff > Decimal("0.00"):
            insights.append({
                "level": "warning",
                "title": f"Spending increased by {pct}% compared to {previous_month}",
                "detail": f"Recorded expenses rose from {prev_exp} in {previous_month} to {cur_exp} in {current_month}.",
            })
        elif diff < Decimal("0.00"):
            insights.append({
                "level": "positive",
                "title": f"Spending decreased by {pct}% compared to {previous_month}",
                "detail": f"Recorded expenses dropped from {prev_exp} in {previous_month} to {cur_exp} in {current_month}.",
            })

    for b in budget_statuses:
        if b["overspent"]:
            insights.append({
                "level": "danger",
                "title": f"{b['category']} budget exceeded ({b['percent_used']}%)",
                "detail": f"Spent {b['spent']} against a {current_month} limit of {b['limit_amount']}.",
            })
        elif b["near_limit"]:
            insights.append({
                "level": "warning",
                "title": f"{b['category']} spending is approaching its budget ({b['percent_used']}%)",
                "detail": f"Remaining budget for {current_month}: {b['remaining']}.",
            })

    if current_summary["income"] > Decimal("0.00") and current_summary["net_balance"] > Decimal("0.00"):
        insights.append({
            "level": "positive",
            "title": f"Positive net balance in {current_month} ({current_summary['savings_rate']}% savings rate)",
            "detail": f"Income ({current_summary['income']}) exceeded expenses ({current_summary['expenses']}). Educational summary only — not financial advice.",
        })

    return insights
