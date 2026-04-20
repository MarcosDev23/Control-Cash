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

transactions_bp = Blueprint("transactions", __name__, url_prefix="/transactions")


@transactions_bp.route("/")
@login_required
@permission_required("transactions")
def index():
    sync_all_transaction_statuses()

    transaction_type = request.args.get("type", "").strip()
    category_id = request.args.get("category_id", "").strip()
    start_date = request.args.get("start_date", "").strip()
    end_date = request.args.get("end_date", "").strip()

    query = Transaction.query.order_by(
        Transaction.launch_date.desc(),
        Transaction.created_at.desc()
    )

    if transaction_type in ["receita", "despesa"]:
        query = query.filter(Transaction.type == transaction_type)

    if category_id.isdigit():
        query = query.filter(Transaction.category_id == int(category_id))

    parsed_start = parse_date(start_date)
    parsed_end = parse_date(end_date)

    if parsed_start:
        query = query.filter(Transaction.launch_date >= parsed_start)

    if parsed_end:
        query = query.filter(Transaction.launch_date <= parsed_end)

    transactions = query.all()

    total_income = Decimal("0.00")
    total_expense = Decimal("0.00")

    for item in transactions:
        amount = Decimal(str(item.amount))
        if item.type == "receita":
            total_income += amount
        elif item.type == "despesa":
            total_expense += amount

    balance = total_income - total_expense
    categories = Category.query.order_by(Category.name.asc()).all()

    filters = {
        "type": transaction_type,
        "category_id": category_id,
        "start_date": start_date,
        "end_date": end_date,
    }

    return render_template(
        "transactions/index.html",
        transactions=transactions,
        categories=categories,
        total_income=total_income,
        total_expense=total_expense,
        balance=balance,
        filters=filters
    )


@transactions_bp.route("/new", methods=["GET", "POST"])
@login_required
def create():
    categories = Category.query.filter_by(active=True).order_by(Category.name.asc()).all()

    if request.method == "POST":
        transaction_type = request.form.get("type", "").strip()
        description = request.form.get("description", "").strip()
        amount = parse_amount(request.form.get("amount", ""))
        launch_date = parse_date(request.form.get("launch_date", ""))
        due_date = parse_date(request.form.get("due_date", ""))
        payment_date = parse_date(request.form.get("payment_date", ""))
        category_id = request.form.get("category_id", "").strip()
        client_supplier = request.form.get("client_supplier", "").strip()
        payment_method = request.form.get("payment_method", "").strip()
        notes = request.form.get("notes", "").strip()

        if transaction_type not in ["receita", "despesa"]:
            flash("Tipo de lançamento inválido.", "danger")
            return render_template("transactions/form.html", transaction=None, categories=categories)

        if not description:
            flash("Informe a descrição do lançamento.", "danger")
            return render_template("transactions/form.html", transaction=None, categories=categories)

        if amount is None:
            flash("Informe um valor válido maior que zero.", "danger")
            return render_template("transactions/form.html", transaction=None, categories=categories)

        if not launch_date:
            flash("Informe a data do lançamento.", "danger")
            return render_template("transactions/form.html", transaction=None, categories=categories)

        if not category_id.isdigit():
            flash("Selecione uma categoria válida.", "danger")
            return render_template("transactions/form.html", transaction=None, categories=categories)

        category = Category.query.get(int(category_id))
        if not category:
            flash("Categoria não encontrada.", "danger")
            return render_template("transactions/form.html", transaction=None, categories=categories)

        if category.type not in [transaction_type, "ambos"]:
            flash("A categoria selecionada não é compatível com o tipo do lançamento.", "danger")
            return render_template("transactions/form.html", transaction=None, categories=categories)

        transaction = Transaction(
            type=transaction_type,
            origin="manual",
            description=description,
            amount=amount,
            status="pendente",
            launch_date=launch_date,
            due_date=due_date,
            payment_date=payment_date,
            client_supplier=client_supplier or None,
            payment_method=payment_method or None,
            notes=notes or None,
            category_id=category.id,
            user_id=current_user.id
        )

        sync_transaction_status(transaction)

        db.session.add(transaction)
        db.session.commit()

        flash("Lançamento cadastrado com sucesso.", "success")
        return redirect(url_for("transactions.index"))

    return render_template("transactions/form.html", transaction=None, categories=categories)


@transactions_bp.route("/<int:transaction_id>/edit", methods=["GET", "POST"])
@login_required
def edit(transaction_id):
    transaction = Transaction.query.get_or_404(transaction_id)
    categories = Category.query.order_by(Category.name.asc()).all()

    if request.method == "POST":
        transaction_type = request.form.get("type", "").strip()
        description = request.form.get("description", "").strip()
        amount = parse_amount(request.form.get("amount", ""))
        launch_date = parse_date(request.form.get("launch_date", ""))
        due_date = parse_date(request.form.get("due_date", ""))
        payment_date = parse_date(request.form.get("payment_date", ""))
        category_id = request.form.get("category_id", "").strip()
        client_supplier = request.form.get("client_supplier", "").strip()
        payment_method = request.form.get("payment_method", "").strip()
        notes = request.form.get("notes", "").strip()

        if transaction_type not in ["receita", "despesa"]:
            flash("Tipo de lançamento inválido.", "danger")
            return render_template("transactions/form.html", transaction=transaction, categories=categories)

        if not description:
            flash("Informe a descrição do lançamento.", "danger")
            return render_template("transactions/form.html", transaction=transaction, categories=categories)

        if amount is None:
            flash("Informe um valor válido maior que zero.", "danger")
            return render_template("transactions/form.html", transaction=transaction, categories=categories)

        if not launch_date:
            flash("Informe a data do lançamento.", "danger")
            return render_template("transactions/form.html", transaction=transaction, categories=categories)

        if not category_id.isdigit():
            flash("Selecione uma categoria válida.", "danger")
            return render_template("transactions/form.html", transaction=transaction, categories=categories)

        category = Category.query.get(int(category_id))
        if not category:
            flash("Categoria não encontrada.", "danger")
            return render_template("transactions/form.html", transaction=transaction, categories=categories)

        if category.type not in [transaction_type, "ambos"]:
            flash("A categoria selecionada não é compatível com o tipo do lançamento.", "danger")
            return render_template("transactions/form.html", transaction=transaction, categories=categories)

        transaction.type = transaction_type
        transaction.description = description
        transaction.amount = amount
        transaction.launch_date = launch_date
        transaction.due_date = due_date
        transaction.payment_date = payment_date
        transaction.category_id = category.id
        transaction.client_supplier = client_supplier or None
        transaction.payment_method = payment_method or None
        transaction.notes = notes or None

        sync_transaction_status(transaction)

        db.session.commit()

        flash("Lançamento atualizado com sucesso.", "success")
        return redirect(url_for("transactions.index"))

    return render_template("transactions/form.html", transaction=transaction, categories=categories)


@transactions_bp.route("/<int:transaction_id>/delete", methods=["POST"])
@login_required
def delete(transaction_id):
    transaction = Transaction.query.get_or_404(transaction_id)

    db.session.delete(transaction)
    db.session.commit()

    flash("Lançamento excluído com sucesso.", "success")
    return redirect(url_for("transactions.index"))