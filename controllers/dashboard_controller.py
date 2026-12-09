from flask import Blueprint, render_template, session

from controllers.auth_helpers import officer_required, visitor_required
from models.officer_model import get_officer_dashboard_stats, get_recent_pass_requests
from models.visitor_model import get_current_pass_request_status, get_visitor_dashboard_stats

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/officer/dashboard", methods=["GET"])
@officer_required
def officer_dashboard():
    return render_template(
        "officer_dashboard.html",
        stats=get_officer_dashboard_stats(),
        recent_requests=get_recent_pass_requests(5),
    )


@dashboard_bp.route("/visitor/dashboard", methods=["GET"])
@visitor_required
def visitor_dashboard():
    visitor_id = session["user_id"]
    return render_template(
        "visitor_dashboard.html",
        stats=get_visitor_dashboard_stats(visitor_id),
        current_requests=get_current_pass_request_status(visitor_id),
    )
