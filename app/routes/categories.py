from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from sqlalchemy import func

from app.extensions import db
from app.models.category import Category
from app.security.access import permission_required

categories_bp = Blueprint("categories", __name__, url_prefix="/categories")


@categories_bp.route("/")
@login_required
@permission_required("categories")
def index():
    categories = Category.query.order_by(Category.active.desc(), Category.name.asc()).all()
    return render_template("categories/index.html", categories=categories)


@categories_bp.route("/new", methods=["GET", "POST"])
@login_required
def create():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        category_type = request.form.get("type", "").strip()
        color = request.form.get("color", "#2563eb").strip() or "#2563eb"

        if not name:
            flash("Informe o nome da categoria.", "danger")
            return render_template("categories/form.html", category=None)

        if category_type not in ["receita", "despesa", "ambos"]:
            flash("Tipo de categoria inválido.", "danger")
            return render_template("categories/form.html", category=None)

        existing = Category.query.filter(func.lower(Category.name) == name.lower()).first()
        if existing:
            flash("Já existe uma categoria com esse nome.", "danger")
            return render_template("categories/form.html", category=None)

        category = Category(
            name=name,
            type=category_type,
            color=color,
            active=True
        )

        db.session.add(category)
        db.session.commit()

        flash("Categoria cadastrada com sucesso.", "success")
        return redirect(url_for("categories.index"))

    return render_template("categories/form.html", category=None)


@categories_bp.route("/<int:category_id>/edit", methods=["GET", "POST"])
@login_required
def edit(category_id):
    category = Category.query.get_or_404(category_id)

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        category_type = request.form.get("type", "").strip()
        color = request.form.get("color", "#2563eb").strip() or "#2563eb"

        if not name:
            flash("Informe o nome da categoria.", "danger")
            return render_template("categories/form.html", category=category)

        if category_type not in ["receita", "despesa", "ambos"]:
            flash("Tipo de categoria inválido.", "danger")
            return render_template("categories/form.html", category=category)

        existing = Category.query.filter(
            func.lower(Category.name) == name.lower(),
            Category.id != category.id
        ).first()
        if existing:
            flash("Já existe outra categoria com esse nome.", "danger")
            return render_template("categories/form.html", category=category)

        category.name = name
        category.type = category_type
        category.color = color

        db.session.commit()

        flash("Categoria atualizada com sucesso.", "success")
        return redirect(url_for("categories.index"))

    return render_template("categories/form.html", category=category)


@categories_bp.route("/<int:category_id>/toggle", methods=["POST"])
@login_required
def toggle(category_id):
    category = Category.query.get_or_404(category_id)
    category.active = not category.active
    db.session.commit()

    if category.active:
        flash("Categoria ativada com sucesso.", "success")
    else:
        flash("Categoria desativada com sucesso.", "warning")

    return redirect(url_for("categories.index"))


@categories_bp.route("/<int:category_id>/delete", methods=["POST"])
@login_required
def delete(category_id):
    category = Category.query.get_or_404(category_id)

    if category.transactions:
        flash("Não é possível excluir uma categoria que possui lançamentos vinculados.", "danger")
        return redirect(url_for("categories.index"))

    db.session.delete(category)
    db.session.commit()

    flash("Categoria excluída com sucesso.", "success")
    return redirect(url_for("categories.index"))