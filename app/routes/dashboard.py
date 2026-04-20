from datetime import date
from decimal import Decimal

from flask import Blueprint, render_template
from flask_login import login_required
from sqlalchemy import extract, func

from app.models.transaction import Transaction
from app.services.transaction_status import sync_all_transaction_statuses
from app.utils.finance import get_flow_date
from app.security.access import permission_required

dashboard_bp = Blueprint("dashboard", __name__, url_prefix="/dashboard")

MONTH_LABELS = [
    "Jan", "Fev", "Mar", "Abr", "Mai", "Jun",
    "Jul", "Ago", "Set", "Out", "Nov", "Dez"
]


@dashboard_bp.route("/")
@login_required
@permission_required("dashboard")
def index():
    sync_all_transaction_statuses()

    today = date.today()
    flow_date_expr = func.coalesce(
        Transaction.payment_date,
        Transaction.due_date,
        Transaction.launch_date
    )

    monthly_transactions = Transaction.query.filter(
        extract("month", flow_date_expr) == today.month,
        extract("year", flow_date_expr) == today.year
    ).all()

    total_income = Decimal("0.00")
    total_expense = Decimal("0.00")

    for item in monthly_transactions:
        amount = Decimal(str(item.amount))
        if item.type == "receita":
            total_income += amount
        elif item.type == "despesa":
            total_expense += amount

    balance = total_income - total_expense

    pending_payables = Transaction.query.filter(
        Transaction.type == "despesa",
        Transaction.origin == "conta_pagar",
        Transaction.status.in_(["pendente", "atrasado"])
    ).order_by(Transaction.due_date.asc()).limit(5).all()

    pending_receivables = Transaction.query.filter(
        Transaction.type == "receita",
        Transaction.origin == "conta_receber",
        Transaction.status.in_(["pendente", "atrasado"])
    ).order_by(Transaction.due_date.asc()).limit(5).all()

    yearly_transactions = Transaction.query.filter(
        extract("year", flow_date_expr) == today.year
    ).all()

    chart_income = [0.0] * 12
    chart_expense = [0.0] * 12

    for item in yearly_transactions:
        flow_date = get_flow_date(item)
        if not flow_date:
            continue

        month_index = flow_date.month - 1
        value = float(item.amount)

        if item.type == "receita":
            chart_income[month_index] += value
        elif item.type == "despesa":
            chart_expense[month_index] += value

    total_pending_payables = Transaction.query.filter(
        Transaction.type == "despesa",
        Transaction.origin == "conta_pagar",
        Transaction.status == "pendente"
    ).count()

    total_pending_receivables = Transaction.query.filter(
        Transaction.type == "receita",
        Transaction.origin == "conta_receber",
        Transaction.status == "pendente"
    ).count()

    return render_template(
        "dashboard/index.html",
        total_income=total_income,
        total_expense=total_expense,
        balance=balance,
        pending_payables=pending_payables,
        pending_receivables=pending_receivables,
        total_pending_payables=total_pending_payables,
        total_pending_receivables=total_pending_receivables,
        chart_labels=MONTH_LABELS,
        chart_income=chart_income,
        chart_expense=chart_expense
    )