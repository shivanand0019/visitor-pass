from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from controllers.auth_helpers import visitor_required
from models.history_model import HISTORY_STATUS_OPTIONS, get_visitor_pass_history
from models.officer_model import STATUS_FILTER_OPTIONS, get_visit_purpose_filter_options
from models.visitor_model import (
    get_browse_pass_records,
    get_passes_for_apply_select,
    get_visitor_applications,
    insert_pass_request,
    validate_pass_request_form,
)

visitor_bp = Blueprint("visitor", __name__, url_prefix="/visitor")


@visitor_bp.route("/passes", methods=["GET"])
@visitor_required
def passes():
    filters = {
        "search_pass_number": request.args.get("search_pass_number", "").strip(),
        "search_visitor_type": request.args.get("search_visitor_type", "").strip(),
        "status": request.args.get("status", "All Status").strip() or "All Status",
        "purpose": request.args.get("purpose", "All Purposes").strip() or "All Purposes",
    }
    records = get_browse_pass_records(
        session["user_id"],
        filters["search_pass_number"],
        filters["search_visitor_type"],
        filters["status"],
        filters["purpose"],
    )
    return render_template(
        "visitor_passes.html",
        passes=records,
        filters=filters,
        status_options=STATUS_FILTER_OPTIONS,
        purpose_options=get_visit_purpose_filter_options(),
    )


@visitor_bp.route("/passes/apply", methods=["GET", "POST"])
@visitor_required
def apply_pass():
    visitor_id = session["user_id"]
    if request.method == "POST":
        pass_id = request.form.get("pass_id", "").strip()
        errors = validate_pass_request_form(visitor_id, pass_id)
        if errors:
            for message in errors:
                flash(message, "error")
            return render_template(
                "visitor_apply_pass.html",
                pass_options=get_passes_for_apply_select(visitor_id),
                selected_pass_id=pass_id,
            )
        insert_pass_request(visitor_id, pass_id)
        flash("Pass request submitted successfully.", "success")
        return redirect(url_for("visitor.applications"))

    return render_template(
        "visitor_apply_pass.html",
        pass_options=get_passes_for_apply_select(visitor_id),
        selected_pass_id=request.args.get("pass_id", "").strip(),
    )


@visitor_bp.route("/applications", methods=["GET"])
@visitor_required
def applications():
    return render_template(
        "visitor_applications.html",
        applications=get_visitor_applications(session["user_id"]),
    )


@visitor_bp.route("/history", methods=["GET"])
@visitor_required
def history():
    date_filter = request.args.get("date", "").strip()
    status_filter = request.args.get("status", "All Status").strip() or "All Status"
    return render_template(
        "visitor_history.html",
        records=get_visitor_pass_history(session["user_id"], date_filter, status_filter),
        date_filter=date_filter,
        status_filter=status_filter,
        status_options=HISTORY_STATUS_OPTIONS,
    )
