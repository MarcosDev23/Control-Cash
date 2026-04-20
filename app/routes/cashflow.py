from collections import defaultdict
from datetime import date
from decimal import Decimal

from flask import Blueprint, render_template, request
from flask_login import login_required
from sqlalchemy import extract, func

from app.models.transaction import Transaction
from app.services.transaction_status import sync_all_transaction_statuses
from app.utils.finance import get_flow_date
from app.security.access import permission_required

cashflow_bp = Blueprint("cashflow", __name__, url_prefix="/cashflow")

MONTH_OPTIONS = [
    (1, "Janeiro"), (2, "Fevereiro"), (3, "Março"), (4, "Abril"),
    (5, "Maio"), (6, "Junho"), (7, "Julho"), (8, "Agosto"),
    (9, "Setembro"), (10, "Outubro"), (11, "Novembro"), (12, "Dezembro")
]


@cashflow_bp.route("/")
@login_required
@permission_required("cashflow")
def index():
    sync_all_transaction_statuses()

    today = date.today()
    selected_month = request.args.get("month", type=int) or today.month
    selected_year = request.args.get("year", type=int) or today.year

    flow_date_expr = func.coalesce(
        Transaction.payment_date,
        Transaction.due_date,
        Transaction.launch_date
    )

    transactions = Transaction.query.filter(
        extract("month", flow_date_expr) == selected_month,
        extract("year", flow_date_expr) == selected_year
    ).order_by(flow_date_expr.asc(), Transaction.id.asc()).all()

    total_income = Decimal("0.00")
    total_expense = Decimal("0.00")
    grouped = defaultdict(lambda: {"income": Decimal("0.00"), "expense": Decimal("0.00")})

    for item in transactions:
        flow_date = get_flow_date(item)
        if not flow_date:
            continue

        amount = Decimal(str(item.amount))

        if item.type == "receita":
            total_income += amount
            grouped[flow_date]["income"] += amount
        elif item.type == "despesa":
            total_expense += amount
            grouped[flow_date]["expense"] += amount

    balance = total_income - total_expense

    daily_rows = []
    running_balance = Decimal("0.00")

    for flow_day in sorted(grouped.keys()):
        income = grouped[flow_day]["income"]
        expense = grouped[flow_day]["expense"]
        running_balance += income - expense

        daily_rows.append({
            "date": flow_day,
            "income": income,
            "expense": expense,
            "balance": running_balance
        })

    year_options = list(range(today.year - 2, today.year + 3))

    return render_template(
        "cashflow/index.html",
        transactions=transactions,
        total_income=total_income,
        total_expense=total_expense,
        balance=balance,
        daily_rows=daily_rows,
        selected_month=selected_month,
        selected_year=selected_year,
        month_options=MONTH_OPTIONS,
        year_options=year_options
    )