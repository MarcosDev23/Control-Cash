from flask import Blueprint, render_template, request
from flask_login import login_required

from app.services.analytics_service import (
    MONTH_OPTIONS,
    normalize_month_year,
    get_month_label,
    build_goal_indicators,
)
from app.services.transaction_status import sync_all_transaction_statuses
from app.security.access import permission_required

indicators_bp = Blueprint("indicators", __name__, url_prefix="/indicators")


@indicators_bp.route("/")
@login_required
@permission_required("indicators")
def index():
    sync_all_transaction_statuses()

    month, year = normalize_month_year(
        request.args.get("month"),
        request.args.get("year")
    )

    summary, rows, goal_stats = build_goal_indicators(month, year)
    month_label = get_month_label(month, year)

    chart_labels = [f"{row['category_name']} ({row['type']})" for row in rows if row["has_goal"]]
    chart_actual = [float(row["actual"]) for row in rows if row["has_goal"]]
    chart_target = [float(row["target"]) for row in rows if row["has_goal"]]

    return render_template(
        "indicators/index.html",
        month=month,
        year=year,
        month_label=month_label,
        month_options=MONTH_OPTIONS,
        summary=summary,
        rows=rows,
        goal_stats=goal_stats,
        chart_labels=chart_labels,
        chart_actual=chart_actual,
        chart_target=chart_target
    )