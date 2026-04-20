from decimal import Decimal

from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user

from app.extensions import db
from app.models.category import Category
from app.models.transaction import Transaction
from app.services.transaction_status import (
    sync_all_transaction_statuses,
    sync_transaction_status,
)
from app.utils.finance import parse_date, parse_amount
from app.security.access import permission_required

receivables_bp = Blueprint("receivables", __name__, url_prefix="/receivables")


@receivables_bp.route("/")
@login_required
@permission_required("receivables")
def index():
    sync_all_transaction_statuses()

    status = request.args.get("status", "").strip()
    start_date = request.args.get("start_date", "").strip()
    end_date = request.args.get("end_date", "").strip()

    query = Transaction.query.filter(
        Transaction.type == "receita",
        Transaction.origin == "conta_receber"
    ).order_by(Transaction.due_date.asc(), Transaction.created_at.desc())

    if status in ["pendente", "recebido", "atrasado"]:
        query = query.filter(Transaction.status == status)

    parsed_start = parse_date(start_date)
    parsed_end = parse_date(end_date)

    if parsed_start:
        query = query.filter(Transaction.due_date >= parsed_start)

    if parsed_end:
        query = query.filter(Transaction.due_date <= parsed_end)

    accounts = query.all()

    total_pending = Decimal("0.00")
    total_received = Decimal("0.00")
    total_overdue = Decimal("0.00")

    for item in accounts:
        value = Decimal(str(item.amount))
        if item.status == "pendente":
            total_pending += value
        elif item.status == "recebido":
            total_received += value
        elif item.status == "atrasado":
            total_overdue += value

    filters = {
        "status": status,
        "start_date": start_date,
        "end_date": end_date
    }

    return render_template(
        "receivables/index.html",
        accounts=accounts,
        total_pending=total_pending,
        total_received=total_received,
        total_overdue=total_overdue,
        filters=filters
    )


@receivables_bp.route("/new", methods=["GET", "POST"])
@login_required
def create():
    categories = Category.query.filter(
        Category.active.is_(True),
        Category.type.in_(["receita", "ambos"])
    ).order_by(Category.name.asc()).all()

    if request.method == "POST":
        description = request.form.get("description", "").strip()
        amount = parse_amount(request.form.get("amount", ""))
        launch_date = parse_date(request.form.get("launch_date", ""))
        due_date = parse_date(request.form.get("due_date", ""))
        payment_date = parse_date(request.form.get("payment_date", ""))
        category_id = request.form.get("category_id", "").strip()
        client_supplier = request.form.get("client_supplier", "").strip()
        payment_method = request.form.get("payment_method", "").strip()
        notes = request.form.get("notes", "").strip()

        if not description:
            flash("Informe a descrição da conta.", "danger")
            return render_template("receivables/form.html", account=None, categories=categories)

        if amount is None:
            flash("Informe um valor válido.", "danger")
            return render_template("receivables/form.html", account=None, categories=categories)

        if not launch_date:
            flash("Informe a data do lançamento.", "danger")
            return render_template("receivables/form.html", account=None, categories=categories)

        if not due_date:
            flash("Informe a data de vencimento.", "danger")
            return render_template("receivables/form.html", account=None, categories=categories)

        if not category_id.isdigit():
            flash("Selecione uma categoria válida.", "danger")
            return render_template("receivables/form.html", account=None, categories=categories)

        transaction = Transaction(
            type="receita",
            origin="conta_receber",
            description=description,
            amount=amount,
            status="pendente",
            launch_date=launch_date,
            due_date=due_date,
            payment_date=payment_date,
            client_supplier=client_supplier or None,
            payment_method=payment_method or None,
            notes=notes or None,
            category_id=int(category_id),
            user_id=current_user.id
        )

        sync_transaction_status(transaction)

        db.session.add(transaction)
        db.session.commit()

        flash("Conta a receber cadastrada com sucesso.", "success")
        return redirect(url_for("receivables.index"))

    return render_template("receivables/form.html", account=None, categories=categories)


@receivables_bp.route("/<int:account_id>/edit", methods=["GET", "POST"])
@login_required
def edit(account_id):
    account = Transaction.query.get_or_404(account_id)
    categories = Category.query.filter(
        Category.type.in_(["receita", "ambos"])
    ).order_by(Category.name.asc()).all()

    if request.method == "POST":
        description = request.form.get("description", "").strip()
        amount = parse_amount(request.form.get("amount", ""))
        launch_date = parse_date(request.form.get("launch_date", ""))
        due_date = parse_date(request.form.get("due_date", ""))
        payment_date = parse_date(request.form.get("payment_date", ""))
        category_id = request.form.get("category_id", "").strip()
        client_supplier = request.form.get("client_supplier", "").strip()
        payment_method = request.form.get("payment_method", "").strip()
        notes = request.form.get("notes", "").strip()

        if not description:
            flash("Informe a descrição da conta.", "danger")
            return render_template("receivables/form.html", account=account, categories=categories)

        if amount is None:
            flash("Informe um valor válido.", "danger")
            return render_template("receivables/form.html", account=account, categories=categories)

        if not launch_date:
            flash("Informe a data do lançamento.", "danger")
            return render_template("receivables/form.html", account=account, categories=categories)

        if not due_date:
            flash("Informe a data de vencimento.", "danger")
            return render_template("receivables/form.html", account=account, categories=categories)

        if not category_id.isdigit():
            flash("Selecione uma categoria válida.", "danger")
            return render_template("receivables/form.html", account=account, categories=categories)

        account.description = description
        account.amount = amount
        account.launch_date = launch_date
        account.due_date = due_date
        account.payment_date = payment_date
        account.category_id = int(category_id)
        account.client_supplier = client_supplier or None
        account.payment_method = payment_method or None
        account.notes = notes or None

        sync_transaction_status(account)

        db.session.commit()

        flash("Conta a receber atualizada com sucesso.", "success")
        return redirect(url_for("receivables.index"))

    return render_template("receivables/form.html", account=account, categories=categories)


@receivables_bp.route("/<int:account_id>/delete", methods=["POST"])
@login_required
def delete(account_id):
    account = Transaction.query.get_or_404(account_id)

    db.session.delete(account)
    db.session.commit()

    flash("Conta a receber excluída com sucesso.", "success")
    return redirect(url_for("receivables.index"))