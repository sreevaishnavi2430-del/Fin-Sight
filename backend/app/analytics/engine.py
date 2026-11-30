"""Reusable analytics computations for FinSight."""
from collections import defaultdict
from decimal import Decimal
from typing import Any

from app.models.entities import Transaction


def compute_category_totals(expenses: list[Transaction]) -> dict[str, Decimal]:
    totals: dict[str, Decimal] = defaultdict(Decimal)
    for row in expenses:
        totals[row.category] += row.amount
    return dict(totals)


def compute_monthly_totals(expenses: list[Transaction]) -> dict[str, Decimal]:
    totals: dict[str, Decimal] = defaultdict(Decimal)
    for row in expenses:
        totals[row.date.strftime("%Y-%m")] += row.amount
    return dict(totals)


def compute_savings_rate(income: Decimal, expenses: Decimal) -> float | None:
    if income <= 0:
        return None
    return round(float((income - expenses) / income * 100), 1)


def compute_budget_status(spent: Decimal, limit: Decimal) -> dict[str, Any]:
    if limit <= 0:
        return {"usage_percent": 0, "status": "Safe"}
    percent = float(spent / limit * 100)
    status = "Exceeded" if percent > 100 else "Critical" if percent >= 90 else "Warning" if percent >= 70 else "Safe"
    return {"usage_percent": round(percent, 1), "status": status}


def month_over_month_change(monthly_totals: dict[str, Decimal]) -> dict[str, Any] | None:
    months = sorted(monthly_totals.keys())
    if len(months) < 2:
        return None
    prior = float(monthly_totals[months[-2]])
    current = float(monthly_totals[months[-1]])
    if prior == 0:
        return None
    change = round((current - prior) / prior * 100, 1)
    return {
        "prior_month": months[-2],
        "current_month": months[-1],
        "prior_amount": prior,
        "current_amount": current,
        "change_percent": change,
        "direction": "increased" if change > 0 else "decreased",
    }


def compute_payment_method_breakdown(transactions: list[Transaction]) -> list[dict]:
    totals: dict[str, Decimal] = defaultdict(Decimal)
    counts: dict[str, int] = defaultdict(int)
    for row in transactions:
        if row.type == "expense":
            totals[row.payment_method] += row.amount
            counts[row.payment_method] += 1
    return sorted(
        [{"method": method, "amount": float(totals[method]), "count": counts[method]} for method in totals],
        key=lambda x: x["amount"],
        reverse=True,
    )


def compute_daily_average(expenses: list[Transaction]) -> float | None:
    if not expenses:
        return None
    dates = {r.date for r in expenses}
    total = sum(float(r.amount) for r in expenses)
    span = max(1, (max(dates) - min(dates)).days + 1)
    return round(total / span, 2)
