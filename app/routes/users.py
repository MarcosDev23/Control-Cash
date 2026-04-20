from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from sqlalchemy import func, or_

from app.extensions import db
from app.models.user import User
from app.security.access import permission_required, ROLE_LABELS

users_bp = Blueprint("users", __name__, url_prefix="/settings/users")


@users_bp.route("/")
@login_required
@permission_required("settings")
def index():
    q = (request.args.get("q") or "").strip()
    page = request.args.get("page", 1, type=int)

    query = User.query

    if q:
        query = query.filter(
            or_(
                User.name.ilike(f"%{q}%"),
                User.email.ilike(f"%{q}%"),
                User.role.ilike(f"%{q}%")
            )
        )

    pagination = query.order_by(
        User.active.desc(),
        User.name.asc()
    ).paginate(page=page, per_page=10, error_out=False)

    return render_template(
        "users/index.html",
        users=pagination.items,
        pagination=pagination,
        q=q,
        role_labels=ROLE_LABELS
    )


@users_bp.route("/new", methods=["GET", "POST"])
@login_required
@permission_required("settings")
def create():
    if request.method == "POST":
        name = (request.form.get("name") or "").strip()
        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""
        role = (request.form.get("role") or "").strip()
        active = request.form.get("active") == "1"

        if not name:
            flash("Informe o nome do usuário.", "danger")
            return render_template("users/form.html", user=None, role_labels=ROLE_LABELS)

        if not email:
            flash("Informe o e-mail do usuário.", "danger")
            return render_template("users/form.html", user=None, role_labels=ROLE_LABELS)

        if not password or len(password) < 6:
            flash("A senha deve ter pelo menos 6 caracteres.", "danger")
            return render_template("users/form.html", user=None, role_labels=ROLE_LABELS)

        if role not in ROLE_LABELS:
            flash("Perfil inválido.", "danger")
            return render_template("users/form.html", user=None, role_labels=ROLE_LABELS)

        existing = User.query.filter(func.lower(User.email) == email.lower()).first()
        if existing:
            flash("Já existe um usuário com este e-mail.", "danger")
            return render_template("users/form.html", user=None, role_labels=ROLE_LABELS)

        user = User(
            name=name,
            email=email,
            role=role,
            active=active
        )
        user.set_password(password)

        db.session.add(user)
        db.session.commit()

        flash("Usuário criado com sucesso.", "success")
        return redirect(url_for("users.index"))

    return render_template("users/form.html", user=None, role_labels=ROLE_LABELS)


@users_bp.route("/<int:user_id>/edit", methods=["GET", "POST"])
@login_required
@permission_required("settings")
def edit(user_id):
    user = User.query.get_or_404(user_id)

    if request.method == "POST":
        name = (request.form.get("name") or "").strip()
        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""
        role = (request.form.get("role") or "").strip()
        active = request.form.get("active") == "1"

        if not name:
            flash("Informe o nome do usuário.", "danger")
            return render_template("users/form.html", user=user, role_labels=ROLE_LABELS)

        if not email:
            flash("Informe o e-mail do usuário.", "danger")
            return render_template("users/form.html", user=user, role_labels=ROLE_LABELS)

        if role not in ROLE_LABELS:
            flash("Perfil inválido.", "danger")
            return render_template("users/form.html", user=user, role_labels=ROLE_LABELS)

        existing = User.query.filter(
            func.lower(User.email) == email.lower(),
            User.id != user.id
        ).first()
        if existing:
            flash("Já existe outro usuário com este e-mail.", "danger")
            return render_template("users/form.html", user=user, role_labels=ROLE_LABELS)

        if current_user.id == user.id and role != "admin":
            flash("Você não pode remover seu próprio perfil de administrador.", "danger")
            return render_template("users/form.html", user=user, role_labels=ROLE_LABELS)

        if current_user.id == user.id and not active:
            flash("Você não pode desativar seu próprio usuário.", "danger")
            return render_template("users/form.html", user=user, role_labels=ROLE_LABELS)

        user.name = name
        user.email = email
        user.role = role
        user.active = active

        if password:
            if len(password) < 6:
                flash("A nova senha deve ter pelo menos 6 caracteres.", "danger")
                return render_template("users/form.html", user=user, role_labels=ROLE_LABELS)
            user.set_password(password)

        db.session.commit()

        flash("Usuário atualizado com sucesso.", "success")
        return redirect(url_for("users.index"))

    return render_template("users/form.html", user=user, role_labels=ROLE_LABELS)


@users_bp.route("/<int:user_id>/toggle", methods=["POST"])
@login_required
@permission_required("settings")
def toggle(user_id):
    user = User.query.get_or_404(user_id)

    if current_user.id == user.id:
        flash("Você não pode desativar seu próprio usuário por esta ação.", "danger")
        return redirect(url_for("users.index"))

    user.active = not user.active
    db.session.commit()

    flash("Status do usuário atualizado com sucesso.", "success")
    return redirect(url_for("users.index"))