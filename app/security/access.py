from functools import wraps

from flask import flash, redirect, url_for
from flask_login import current_user


ROLE_LABELS = {
    "admin": "Administrador",
    "financeiro": "Financeiro",
    "analista": "Analista",
    "operador": "Operador",
    "visualizador": "Visualizador",
}

ROLE_ACCESS = {
    "admin": {
        "dashboard",
        "categories",
        "transactions",
        "payables",
        "receivables",
        "cashflow",
        "reports",
        "goals",
        "indicators",
        "closings",
        "settings",
    },
    "financeiro": {
        "dashboard",
        "categories",
        "transactions",
        "payables",
        "receivables",
        "cashflow",
        "reports",
    },
    "analista": {
        "dashboard",
        "reports",
        "indicators",
        "closings",
    },
    "operador": {
        "dashboard",
        "categories",
        "transactions",
        "payables",
        "receivables",
        "cashflow",
    },
    "visualizador": {
        "dashboard",
        "reports",
        "indicators",
    },
}


def get_role_label(role):
    return ROLE_LABELS.get(role, role.title())


def has_access(user, area):
    if not getattr(user, "is_authenticated", False):
        return False

    if not getattr(user, "active", False):
        return False

    role = getattr(user, "role", "visualizador")
    allowed_areas = ROLE_ACCESS.get(role, set())
    return area in allowed_areas


def permission_required(area):
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(*args, **kwargs):
            if not current_user.is_authenticated:
                flash("Faça login para acessar o sistema.", "warning")
                return redirect(url_for("auth.login"))

            if not current_user.active:
                flash("Seu usuário está desativado.", "danger")
                return redirect(url_for("auth.logout"))

            if not has_access(current_user, area):
                flash("Você não tem permissão para acessar esta área.", "danger")
                return redirect(url_for("dashboard.index"))

            return view_func(*args, **kwargs)
        return wrapper
    return decorator