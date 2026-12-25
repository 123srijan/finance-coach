from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from typing import Iterable, Mapping, Any

TWO_PLACES = Decimal("0.01")


def to_decimal(value: Any) -> Decimal:
    if isinstance(value, Decimal):
        return value.quantize(TWO_PLACES, rounding=ROUND_HALF_UP)
    try:
        return Decimal(str(value).strip()).quantize(TWO_PLACES, rounding=ROUND_HALF_UP)
    except (InvalidOperation, ValueError, TypeError) as exc:
        raise ValueError(f"Invalid monetary amount: {value}") from exc


def calculate_monthly_summary(transactions: Iterable[Any]) -> dict:
    income = Decimal("0.00")
    expenses = Decimal("0.00")
    category_totals: dict[str, Decimal] = {}

    for tx in transactions:
        amount = to_decimal(getattr(tx, "amount", tx["amount"] if isinstance(tx, Mapping) else 0))
        tx_type = getattr(tx, "tx_type", tx["tx_type"] if isinstance(tx, Mapping) else "")
        category = getattr(tx, "category", tx["category"] if isinstance(tx, Mapping) else "Other")

        if tx_type == "income":
            income += amount
        elif tx_type == "expense":
            expenses += amount
            category_totals[category] = category_totals.get(category, Decimal("0.00")) + amount

    net_balance = (income - expenses).quantize(TWO_PLACES, rounding=ROUND_HALF_UP)

    if income > Decimal("0.00"):
        savings_rate = ((net_balance / income) * Decimal("100")).quantize(
            Decimal("0.1"), rounding=ROUND_HALF_UP
        )
    else:
        savings_rate = Decimal("0.0")

    return {
        "income": income,
        "expenses": expenses,
        "net_balance": net_balance,
        "savings_rate": savings_rate,
        "category_totals": category_totals,
    }


def evaluate_budgets(budgets: Iterable[Any], category_totals: Mapping[str, Decimal]) -> list[dict]:
    results = []
    for b in budgets:
        category = getattr(b, "category", b["category"] if isinstance(b, Mapping) else "")
        limit_amount = to_decimal(
            getattr(b, "limit_amount", b["limit_amount"] if isinstance(b, Mapping) else 0)
        )
        spent = to_decimal(category_totals.get(category, Decimal("0.00")))
        remaining = (limit_amount - spent).quantize(TWO_PLACES, rounding=ROUND_HALF_UP)
        if limit_amount > Decimal("0.00"):
            pct = ((spent / limit_amount) * Decimal("100")).quantize(
                Decimal("0.1"), rounding=ROUND_HALF_UP
            )
        else:
            pct = Decimal("0.0")

        results.append(
            {
                "id": getattr(b, "id", b.get("id") if isinstance(b, Mapping) else None),
                "category": category,
                "limit_amount": limit_amount,
                "spent": spent,
                "remaining": remaining,
                "percent_used": pct,
                "overspent": spent > limit_amount,
                "near_limit": Decimal("80.0") <= pct <= Decimal("100.0"),
            }
        )
    return results


def evaluate_goal(target_amount: Any, current_amount: Any) -> dict:
    target = to_decimal(target_amount)
    current = to_decimal(current_amount)
    remaining = max(Decimal("0.00"), (target - current).quantize(TWO_PLACES, rounding=ROUND_HALF_UP))
    if target > Decimal("0.00"):
        pct = min(
            Decimal("100.0"),
            ((current / target) * Decimal("100")).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP),
        )
    else:
        pct = Decimal("0.0")
    return {
        "target_amount": target,
        "current_amount": current,
        "remaining": remaining,
        "percent_complete": pct,
    }
