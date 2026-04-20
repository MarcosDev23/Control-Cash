from datetime import date
from decimal import Decimal
from collections import defaultdict

from sqlalchemy import extract, func

from app.models.transaction import Transaction


VALID_TYPES = {"receita", "despesa"}
VALID_ORIGINS = {"manual", "conta_pagar", "conta_receber"}
VALID_STATUSES = {"pendente", "pago", "recebido", "atrasado"}


def get_flow_date_expression():
    return func.coalesce(
        Transaction.payment_date,
        Transaction.due_date,
        Transaction.launch_date
    )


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


def get_report_filters(args):
    month, year = normalize_month_year(args.get("month"), args.get("year"))

    filters = {
        "month": month,
        "year": year,
        "type": (args.get("type") or "").strip(),
        "origin": (args.get("origin") or "").strip(),
        "category_id": (args.get("category_id") or "").strip(),
        "status": (args.get("status") or "").strip(),
    }

    return filters


def query_report_transactions(filters):
    flow_date_expr = get_flow_date_expression()

    query = Transaction.query.filter(
        extract("month", flow_date_expr) == filters["month"],
        extract("year", flow_date_expr) == filters["year"]
    )

    if filters["type"] in VALID_TYPES:
        query = query.filter(Transaction.type == filters["type"])

    if filters["origin"] in VALID_ORIGINS:
        query = query.filter(Transaction.origin == filters["origin"])

    if filters["category_id"].isdigit():
        query = query.filter(Transaction.category_id == int(filters["category_id"]))

    if filters["status"] in VALID_STATUSES:
        query = query.filter(Transaction.status == filters["status"])

    return query.order_by(flow_date_expr.asc(), Transaction.id.asc()).all()


def build_report_summary(transactions):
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


def build_category_summary(transactions):
    grouped = defaultdict(lambda: {
        "income": Decimal("0.00"),
        "expense": Decimal("0.00"),
    })

    for item in transactions:
        category_name = item.category.name if item.category else "Sem categoria"
        value = Decimal(str(item.amount))

        if item.type == "receita":
            grouped[category_name]["income"] += value
        elif item.type == "despesa":
            grouped[category_name]["expense"] += value

    rows = []
    for category_name, values in grouped.items():
        income = values["income"]
        expense = values["expense"]
        balance = income - expense

        rows.append({
            "category": category_name,
            "income": income,
            "expense": expense,
            "balance": balance,
        })

    rows.sort(key=lambda item: item["category"].lower())
    return rows