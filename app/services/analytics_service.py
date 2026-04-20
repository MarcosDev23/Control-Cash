from collections import defaultdict
from datetime import date
from decimal import Decimal

from sqlalchemy import extract, func

from app.models.transaction import Transaction
from app.models.financial_goal import FinancialGoal

MONTH_OPTIONS = [
    (1, "Janeiro"), (2, "Fevereiro"), (3, "Março"), (4, "Abril"),
    (5, "Maio"), (6, "Junho"), (7, "Julho"), (8, "Agosto"),
    (9, "Setembro"), (10, "Outubro"), (11, "Novembro"), (12, "Dezembro")
]


def normalize_month_year(month, year):
    today = date.today()

    try:
        month = int(month)
    except (TypeError, ValueError):
        month = today.month

    try:
        year = int(year)
    except (TypeError, ValueError):
        year = today.year

    if month < 1 or month > 12:
        month = today.month

    return month, year


def get_month_label(month, year):
    labels = {number: label for number, label in MONTH_OPTIONS}
    return f"{labels.get(month, month)}/{year}"


def get_flow_date_expression():
    return func.coalesce(
        Transaction.payment_date,
        Transaction.due_date,
        Transaction.launch_date
    )


def get_month_transactions(month, year):
    flow_date_expr = get_flow_date_expression()

    return Transaction.query.filter(
        extract("month", flow_date_expr) == month,
        extract("year", flow_date_expr) == year
    ).order_by(flow_date_expr.asc(), Transaction.id.asc()).all()


def build_month_summary(transactions):
    total_income = Decimal("0.00")
    total_expense = Decimal("0.00")

    for item in transactions:
        value = Decimal(str(item.amount))
        if item.type == "receita":
            total_income += value
        elif item.type == "despesa":
            total_expense += value

    balance = total_income - total_expense

    return {
        "total_income": total_income,
        "total_expense": total_expense,
        "balance": balance,
        "total_transactions": len(transactions),
    }


def build_category_actuals(transactions):
    grouped = defaultdict(lambda: {
        "category_id": None,
        "category_name": "Sem categoria",
        "type": "",
        "actual": Decimal("0.00"),
        "count": 0,
    })

    for item in transactions:
        category_id = item.category_id or 0
        category_name = item.category.name if item.category else "Sem categoria"
        key = (category_id, item.type)

        grouped[key]["category_id"] = category_id
        grouped[key]["category_name"] = category_name
        grouped[key]["type"] = item.type
        grouped[key]["actual"] += Decimal(str(item.amount))
        grouped[key]["count"] += 1

    rows = list(grouped.values())
    rows.sort(key=lambda row: (row["type"], row["category_name"].lower()))
    return rows


def build_goal_indicators(month, year):
    transactions = get_month_transactions(month, year)
    summary = build_month_summary(transactions)
    actual_rows = build_category_actuals(transactions)

    actual_map = {
        (row["category_id"], row["type"]): row
        for row in actual_rows
    }

    goals = FinancialGoal.query.filter_by(
        month=month,
        year=year,
        active=True
    ).order_by(FinancialGoal.type.asc(), FinancialGoal.category_id.asc()).all()

    rows = []
    seen_keys = set()

    total_goals = 0
    good_goals = 0
    attention_goals = 0

    for goal in goals:
        key = (goal.category_id, goal.type)
        actual_data = actual_map.get(key)

        actual_amount = actual_data["actual"] if actual_data else Decimal("0.00")
        target_amount = Decimal(str(goal.target_amount))

        if target_amount > 0:
            progress_pct = float((actual_amount / target_amount) * 100)
        else:
            progress_pct = 0.0

        if goal.type == "receita":
            variance = actual_amount - target_amount
            status_label = "Atingida" if actual_amount >= target_amount else "Abaixo"
            is_good = actual_amount >= target_amount
        else:
            variance = target_amount - actual_amount
            status_label = "Dentro do limite" if actual_amount <= target_amount else "Acima do limite"
            is_good = actual_amount <= target_amount

        total_goals += 1
        if is_good:
            good_goals += 1
        else:
            attention_goals += 1

        rows.append({
            "category_name": goal.category.name if goal.category else "Sem categoria",
            "type": goal.type,
            "target": target_amount,
            "actual": actual_amount,
            "variance": variance,
            "progress_pct": progress_pct,
            "status_label": status_label,
            "has_goal": True,
            "count": actual_data["count"] if actual_data else 0,
        })

        seen_keys.add(key)

    for row in actual_rows:
        key = (row["category_id"], row["type"])
        if key in seen_keys:
            continue

        rows.append({
            "category_name": row["category_name"],
            "type": row["type"],
            "target": Decimal("0.00"),
            "actual": row["actual"],
            "variance": Decimal("0.00"),
            "progress_pct": 0.0,
            "status_label": "Sem meta",
            "has_goal": False,
            "count": row["count"],
        })

    rows.sort(key=lambda row: (row["type"], row["category_name"].lower()))

    goal_stats = {
        "total_goals": total_goals,
        "good_goals": good_goals,
        "attention_goals": attention_goals,
        "coverage_pct": float((good_goals / total_goals) * 100) if total_goals else 0.0,
    }

    return summary, rows, goal_stats