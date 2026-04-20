from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user

from app.extensions import db
from app.models.monthly_closing import MonthlyClosing
from app.services.analytics_service import (
    MONTH_OPTIONS,
    normalize_month_year,
    get_month_label,
    get_month_transactions,
    build_month_summary,
)
from app.services.transaction_status import sync_all_transaction_statuses
from app.security.access import permission_required

closings_bp = Blueprint("closings", __name__, url_prefix="/closings")


@closings_bp.route("/", methods=["GET", "POST"])
@login_required
@permission_required("closings")
def index():
    sync_all_transaction_statuses()

    if request.method == "POST":
        month, year = normalize_month_year(
            request.form.get("month"),
            request.form.get("year")
        )
        notes = (request.form.get("notes") or "").strip()

        transactions = get_month_transactions(month, year)
        summary = build_month_summary(transactions)

        closing = MonthlyClosing.query.filter_by(month=month, year=year).first()
        created = False

        if not closing:
            closing = MonthlyClosing(
                month=month,
                year=year,
                closed_by_user_id=current_user.id
            )
            db.session.add(closing)
            created = True

        closing.total_income = summary["total_income"]
        closing.total_expense = summary["total_expense"]
        closing.balance = summary["balance"]
        closing.total_transactions = summary["total_transactions"]
        closing.notes = notes or None
        closing.closed_by_user_id = current_user.id

        db.session.commit()

        if created:
            flash("Fechamento mensal criado com sucesso.", "success")
        else:
            flash("Fechamento mensal atualizado com sucesso.", "success")

        return redirect(url_for("closings.index", month=month, year=year))

    month, year = normalize_month_year(
        request.args.get("month"),
        request.args.get("year")
    )

    preview_transactions = get_month_transactions(month, year)
    preview_summary = build_month_summary(preview_transactions)
    month_label = get_month_label(month, year)

    closings = MonthlyClosing.query.order_by(
        MonthlyClosing.year.desc(),
        MonthlyClosing.month.desc()
    ).all()

    existing_closing = MonthlyClosing.query.filter_by(month=month, year=year).first()

    return render_template(
        "closings/index.html",
        closings=closings,
        preview_summary=preview_summary,
        month=month,
        year=year,
        month_label=month_label,
        month_options=MONTH_OPTIONS,
        existing_closing=existing_closing
    )


@closings_bp.route("/<int:closing_id>/delete", methods=["POST"])
@login_required
def delete(closing_id):
    closing = MonthlyClosing.query.get_or_404(closing_id)

    db.session.delete(closing)
    db.session.commit()

    flash("Fechamento excluído com sucesso.", "success")
    return redirect(url_for("closings.index"))