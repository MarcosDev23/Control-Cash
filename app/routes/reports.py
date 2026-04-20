from calendar import month_name
from urllib.parse import urlencode

from flask import Blueprint, render_template, request, send_file
from flask_login import login_required

from app.models.category import Category
from app.services.transaction_status import sync_all_transaction_statuses
from app.services.report_service import (
    get_report_filters,
    query_report_transactions,
    build_report_summary,
    build_category_summary,
)
from app.services.export_service import build_excel_report, build_pdf_report
from app.security.access import permission_required

reports_bp = Blueprint("reports", __name__, url_prefix="/reports")

MONTH_OPTIONS = [
    (1, "Janeiro"), (2, "Fevereiro"), (3, "Março"), (4, "Abril"),
    (5, "Maio"), (6, "Junho"), (7, "Julho"), (8, "Agosto"),
    (9, "Setembro"), (10, "Outubro"), (11, "Novembro"), (12, "Dezembro")
]


def get_month_label(month, year):
    labels = {number: label for number, label in MONTH_OPTIONS}
    return f"{labels.get(month, month_name[month])}/{year}"


@reports_bp.route("/")
@login_required
@permission_required("reports")
def index():
    sync_all_transaction_statuses()

    filters = get_report_filters(request.args)
    transactions = query_report_transactions(filters)
    summary = build_report_summary(transactions)
    category_summary = build_category_summary(transactions)
    categories = Category.query.order_by(Category.name.asc()).all()
    month_label = get_month_label(filters["month"], filters["year"])

    export_query_string = urlencode({
        "month": filters["month"],
        "year": filters["year"],
        "type": filters["type"],
        "origin": filters["origin"],
        "category_id": filters["category_id"],
        "status": filters["status"],
    })

    return render_template(
        "reports/index.html",
        filters=filters,
        transactions=transactions,
        summary=summary,
        category_summary=category_summary,
        categories=categories,
        month_options=MONTH_OPTIONS,
        month_label=month_label,
        export_query_string=export_query_string,
    )


@reports_bp.route("/export/excel")
@login_required
def export_excel():
    sync_all_transaction_statuses()

    filters = get_report_filters(request.args)
    transactions = query_report_transactions(filters)
    summary = build_report_summary(transactions)
    category_summary = build_category_summary(transactions)
    month_label = get_month_label(filters["month"], filters["year"])

    buffer = build_excel_report(
        transactions=transactions,
        summary=summary,
        category_summary=category_summary,
        month_label=month_label,
        applied_filters=filters
    )

    filename = f"controlcash-relatorio-{filters['month']:02d}-{filters['year']}.xlsx"

    return send_file(
        buffer,
        as_attachment=True,
        download_name=filename,
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )


@reports_bp.route("/export/pdf")
@login_required
def export_pdf():
    sync_all_transaction_statuses()

    filters = get_report_filters(request.args)
    transactions = query_report_transactions(filters)
    summary = build_report_summary(transactions)
    category_summary = build_category_summary(transactions)
    month_label = get_month_label(filters["month"], filters["year"])

    buffer = build_pdf_report(
        transactions=transactions,
        summary=summary,
        category_summary=category_summary,
        month_label=month_label
    )

    filename = f"controlcash-relatorio-{filters['month']:02d}-{filters['year']}.pdf"

    return send_file(
        buffer,
        as_attachment=True,
        download_name=filename,
        mimetype="application/pdf"
    )