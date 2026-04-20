from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from sqlalchemy import and_

from app.extensions import db
from app.models.category import Category
from app.models.financial_goal import FinancialGoal
from app.services.analytics_service import MONTH_OPTIONS, normalize_month_year
from app.utils.finance import parse_amount
from app.security.access import permission_required

goals_bp = Blueprint("goals", __name__, url_prefix="/goals")


@goals_bp.route("/")
@login_required
@permission_required("goals")
def index():
    month, year = normalize_month_year(
        request.args.get("month"),
        request.args.get("year")
    )

    goals = FinancialGoal.query.filter_by(
        month=month,
        year=year
    ).order_by(FinancialGoal.type.asc(), FinancialGoal.id.desc()).all()

    return render_template(
        "goals/index.html",
        goals=goals,
        month=month,
        year=year,
        month_options=MONTH_OPTIONS
    )


@goals_bp.route("/new", methods=["GET", "POST"])
@login_required
def create():
    categories = Category.query.filter_by(active=True).order_by(Category.name.asc()).all()

    if request.method == "POST":
        month, year = normalize_month_year(
            request.form.get("month"),
            request.form.get("year")
        )

        goal_type = (request.form.get("type") or "").strip()
        category_id = (request.form.get("category_id") or "").strip()
        target_amount = parse_amount(request.form.get("target_amount", ""))
        notes = (request.form.get("notes") or "").strip()
        active = request.form.get("active") == "1"

        if goal_type not in ["receita", "despesa"]:
            flash("Tipo de meta inválido.", "danger")
            return render_template("goals/form.html", goal=None, categories=categories)

        if not category_id.isdigit():
            flash("Selecione uma categoria válida.", "danger")
            return render_template("goals/form.html", goal=None, categories=categories)

        if target_amount is None:
            flash("Informe um valor de meta válido.", "danger")
            return render_template("goals/form.html", goal=None, categories=categories)

        category = Category.query.get(int(category_id))
        if not category:
            flash("Categoria não encontrada.", "danger")
            return render_template("goals/form.html", goal=None, categories=categories)

        if category.type not in [goal_type, "ambos"]:
            flash("A categoria não é compatível com o tipo da meta.", "danger")
            return render_template("goals/form.html", goal=None, categories=categories)

        existing = FinancialGoal.query.filter(
            and_(
                FinancialGoal.month == month,
                FinancialGoal.year == year,
                FinancialGoal.category_id == category.id,
                FinancialGoal.type == goal_type
            )
        ).first()

        if existing:
            flash("Já existe uma meta para esta categoria, tipo e período.", "danger")
            return render_template("goals/form.html", goal=None, categories=categories)

        goal = FinancialGoal(
            month=month,
            year=year,
            type=goal_type,
            category_id=category.id,
            target_amount=target_amount,
            notes=notes or None,
            active=active
        )

        db.session.add(goal)
        db.session.commit()

        flash("Meta criada com sucesso.", "success")
        return redirect(url_for("goals.index", month=month, year=year))

    return render_template("goals/form.html", goal=None, categories=categories)


@goals_bp.route("/<int:goal_id>/edit", methods=["GET", "POST"])
@login_required
def edit(goal_id):
    goal = FinancialGoal.query.get_or_404(goal_id)
    categories = Category.query.order_by(Category.name.asc()).all()

    if request.method == "POST":
        month, year = normalize_month_year(
            request.form.get("month"),
            request.form.get("year")
        )

        goal_type = (request.form.get("type") or "").strip()
        category_id = (request.form.get("category_id") or "").strip()
        target_amount = parse_amount(request.form.get("target_amount", ""))
        notes = (request.form.get("notes") or "").strip()
        active = request.form.get("active") == "1"

        if goal_type not in ["receita", "despesa"]:
            flash("Tipo de meta inválido.", "danger")
            return render_template("goals/form.html", goal=goal, categories=categories)

        if not category_id.isdigit():
            flash("Selecione uma categoria válida.", "danger")
            return render_template("goals/form.html", goal=goal, categories=categories)

        if target_amount is None:
            flash("Informe um valor de meta válido.", "danger")
            return render_template("goals/form.html", goal=goal, categories=categories)

        category = Category.query.get(int(category_id))
        if not category:
            flash("Categoria não encontrada.", "danger")
            return render_template("goals/form.html", goal=goal, categories=categories)

        if category.type not in [goal_type, "ambos"]:
            flash("A categoria não é compatível com o tipo da meta.", "danger")
            return render_template("goals/form.html", goal=goal, categories=categories)

        existing = FinancialGoal.query.filter(
            and_(
                FinancialGoal.month == month,
                FinancialGoal.year == year,
                FinancialGoal.category_id == category.id,
                FinancialGoal.type == goal_type,
                FinancialGoal.id != goal.id
            )
        ).first()

        if existing:
            flash("Já existe outra meta para esta categoria, tipo e período.", "danger")
            return render_template("goals/form.html", goal=goal, categories=categories)

        goal.month = month
        goal.year = year
        goal.type = goal_type
        goal.category_id = category.id
        goal.target_amount = target_amount
        goal.notes = notes or None
        goal.active = active

        db.session.commit()

        flash("Meta atualizada com sucesso.", "success")
        return redirect(url_for("goals.index", month=month, year=year))

    return render_template("goals/form.html", goal=goal, categories=categories)


@goals_bp.route("/<int:goal_id>/toggle", methods=["POST"])
@login_required
def toggle(goal_id):
    goal = FinancialGoal.query.get_or_404(goal_id)
    goal.active = not goal.active
    db.session.commit()

    flash("Status da meta atualizado com sucesso.", "success")
    return redirect(url_for("goals.index", month=goal.month, year=goal.year))


@goals_bp.route("/<int:goal_id>/delete", methods=["POST"])
@login_required
def delete(goal_id):
    goal = FinancialGoal.query.get_or_404(goal_id)
    month = goal.month
    year = goal.year

    db.session.delete(goal)
    db.session.commit()

    flash("Meta excluída com sucesso.", "success")
    return redirect(url_for("goals.index", month=month, year=year))