"""
Insights engine using Pandas.

All analytics logic is isolated in this service module,
keeping views thin and business logic testable.
"""

from __future__ import annotations

import pandas as pd
from datetime import date, timedelta
from decimal import Decimal
from typing import Any

from django.contrib.auth.models import User

from .models import Transaction, Budget, TransactionType


def _get_transactions_df(user: User) -> pd.DataFrame:
    """Convert user's transactions queryset to a Pandas DataFrame."""
    qs = Transaction.objects.filter(user=user).values(
        "id", "amount", "category", "transaction_type", "date", "description"
    )
    if not qs.exists():
        return pd.DataFrame(
            columns=["id", "amount", "category", "transaction_type", "date", "description"]
        )
    df = pd.DataFrame.from_records(qs)
    df["amount"] = df["amount"].astype(float)
    df["date"] = pd.to_datetime(df["date"])
    df["year_month"] = df["date"].dt.to_period("M")
    return df


def get_summary(user: User) -> dict[str, Any]:
    """Return total income, expense, and balance for the user."""
    df = _get_transactions_df(user)
    if df.empty:
        return {"total_income": 0.0, "total_expense": 0.0, "balance": 0.0}

    income = df[df["transaction_type"] == TransactionType.INCOME]["amount"].sum()
    expense = df[df["transaction_type"] == TransactionType.EXPENSE]["amount"].sum()
    return {
        "total_income": round(income, 2),
        "total_expense": round(expense, 2),
        "balance": round(income - expense, 2),
    }


def get_monthly_trend(user: User, months: int = 6) -> list[dict[str, Any]]:
    """
    Return monthly income vs expense totals for the last N months.
    Used to power the bar/line chart on the dashboard.
    """
    df = _get_transactions_df(user)
    if df.empty:
        return []

    # Restrict to last N months
    cutoff = pd.Timestamp(date.today().replace(day=1)) - pd.DateOffset(months=months - 1)
    df = df[df["date"] >= cutoff]

    pivot = (
        df.groupby(["year_month", "transaction_type"])["amount"]
        .sum()
        .unstack(fill_value=0)
        .reset_index()
    )

    # Ensure both columns exist
    for col in [TransactionType.INCOME, TransactionType.EXPENSE]:
        if col not in pivot.columns:
            pivot[col] = 0.0

    result = []
    for _, row in pivot.iterrows():
        result.append(
            {
                "month": str(row["year_month"]),
                "income": round(float(row.get(TransactionType.INCOME, 0)), 2),
                "expense": round(float(row.get(TransactionType.EXPENSE, 0)), 2),
            }
        )
    return sorted(result, key=lambda x: x["month"])


def get_category_breakdown(user: User) -> list[dict[str, Any]]:
    """
    Return expense totals by category for the current month.
    Used for the pie chart.
    """
    df = _get_transactions_df(user)
    if df.empty:
        return []

    current_period = pd.Period(date.today(), "M")
    df = df[
        (df["transaction_type"] == TransactionType.EXPENSE)
        & (df["year_month"] == current_period)
    ]

    if df.empty:
        return []

    breakdown = df.groupby("category")["amount"].sum().reset_index()
    return [
        {"category": row["category"], "amount": round(float(row["amount"]), 2)}
        for _, row in breakdown.iterrows()
    ]


def get_insights(user: User) -> dict[str, Any]:
    """
    Generate smart financial insights using Pandas:
    - Current month vs previous month spending comparison
    - Highest spending category
    - Savings rate
    - Overspending alert vs last month
    - Budget breach alerts
    """
    df = _get_transactions_df(user)

    today = date.today()
    current_period = pd.Period(today, "M")
    previous_period = current_period - 1

    insights: dict[str, Any] = {
        "current_month_expense": 0.0,
        "previous_month_expense": 0.0,
        "expense_change_pct": 0.0,
        "highest_category": None,
        "highest_category_amount": 0.0,
        "savings_rate": 0.0,
        "alerts": [],
        "budget_alerts": [],
    }

    if df.empty:
        return insights

    expenses_df = df[df["transaction_type"] == TransactionType.EXPENSE]
    income_df = df[df["transaction_type"] == TransactionType.INCOME]

    # Current and previous month expenses
    curr_exp = expenses_df[expenses_df["year_month"] == current_period]["amount"].sum()
    prev_exp = expenses_df[expenses_df["year_month"] == previous_period]["amount"].sum()

    insights["current_month_expense"] = round(curr_exp, 2)
    insights["previous_month_expense"] = round(prev_exp, 2)

    # Percentage change in spending
    if prev_exp > 0:
        change_pct = ((curr_exp - prev_exp) / prev_exp) * 100
        insights["expense_change_pct"] = round(change_pct, 1)
        if change_pct > 20:
            insights["alerts"].append(
                f"Your spending this month is {change_pct:.1f}% higher than last month."
            )

    # Highest spending category (current month)
    if not expenses_df.empty:
        curr_month_exp = expenses_df[expenses_df["year_month"] == current_period]
        if not curr_month_exp.empty:
            cat_totals = curr_month_exp.groupby("category")["amount"].sum()
            top_cat = cat_totals.idxmax()
            insights["highest_category"] = top_cat
            insights["highest_category_amount"] = round(float(cat_totals[top_cat]), 2)

    # Savings rate for current month
    curr_income = income_df[income_df["year_month"] == current_period]["amount"].sum()
    if curr_income > 0:
        savings = curr_income - curr_exp
        savings_rate = (savings / curr_income) * 100
        insights["savings_rate"] = round(savings_rate, 1)
        if savings_rate < 10:
            insights["alerts"].append(
                f"Your savings rate this month is only {savings_rate:.1f}%. Aim for at least 20%."
            )

    # Budget breach alerts
    budgets = Budget.objects.filter(user=user)
    for budget in budgets:
        cat_spend = expenses_df[
            (expenses_df["category"] == budget.category)
            & (expenses_df["year_month"] == current_period)
        ]["amount"].sum()

        if cat_spend >= float(budget.monthly_limit):
            insights["budget_alerts"].append(
                {
                    "category": budget.category,
                    "spent": round(cat_spend, 2),
                    "limit": float(budget.monthly_limit),
                    "message": (
                        f"You've exceeded your {budget.get_category_display()} "
                        f"budget of ${budget.monthly_limit:.2f} (spent ${cat_spend:.2f})"
                    ),
                }
            )
        elif cat_spend >= float(budget.monthly_limit) * 0.8:
            insights["budget_alerts"].append(
                {
                    "category": budget.category,
                    "spent": round(cat_spend, 2),
                    "limit": float(budget.monthly_limit),
                    "message": (
                        f"You're at {(cat_spend/float(budget.monthly_limit)*100):.0f}% "
                        f"of your {budget.get_category_display()} budget."
                    ),
                }
            )

    return insights
