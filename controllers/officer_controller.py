from flask import Blueprint, flash, redirect, render_template, request, url_for

from controllers.auth_helpers import officer_required
from models.history_model import HISTORY_STATUS_OPTIONS, get_officer_pass_history
from models.officer_model import (
    PASS_STATUS_OPTIONS,
    STATUS_FILTER_OPTIONS,
    approve_pass_request,
    delete_pass,
    get_approved_pass_requests,
    get_pass_by_id,
    get_pass_by_number,
    get_pass_by_number_for_other,
    get_pass_records,
    get_review_pass_requests,
    get_visit_purpose_filter_options,
    insert_pass_record,
    issue_pass_request,
    reject_pass_request,
    update_pass_record,
    validate_pass_form,
)

officer_bp = Blueprint("officer", __name__, url_prefix="/officer")


def _read_pass_form():
    return {
        "pass_number": request.form.get("pass_number", "").strip(),
        "visitor_type": request.form.get("visitor_type", "").strip(),
        "visit_purpose": request.form.get("visit_purpose", "").strip(),
        "status": request.form.get("status", "").strip(),
    }


# ------------------------------------------------------------------ passes
@officer_bp.route("/passes", methods=["GET"])
@officer_required
def passes():
    filters = {
        "search_pass_number": request.args.get("search_pass_number", "").strip(),
        "search_visitor_type": request.args.get("search_visitor_type", "").strip(),
        "status": request.args.get("status", "All Status").strip() or "All Status",
        "purpose": request.args.get("purpose", "All Purposes").strip() or "All Purposes",
    }
    records = get_pass_records(
        filters["search_pass_number"],
        filters["search_visitor_type"],
        filters["status"],
        filters["purpose"],
    )
    return render_template(
        "officer_passes.html",
        passes=records,
        filters=filters,
        status_options=STATUS_FILTER_OPTIONS,
        purpose_options=get_visit_purpose_filter_options(),
    )


@officer_bp.route("/passes/add", methods=["GET", "POST"])
@officer_required
def add_pass():
    form = {"pass_number": "", "visitor_type": "", "visit_purpose": "", "status": "Active"}
    if request.method == "POST":
        form = _read_pass_form()
        errors = validate_pass_form(**form)
        if not errors and get_pass_by_number(form["pass_number"]):
            errors.append("Pass number already exists.")
        if errors:
            for message in errors:
                flash(message, "error")
            return render_template("officer_add_pass.html", form=form,
                                   status_options=PASS_STATUS_OPTIONS)
        insert_pass_record(**form)
        flash("Pass added successfully.", "success")
        return redirect(url_for("officer.passes"))
    return render_template("officer_add_pass.html", form=form,
                           status_options=PASS_STATUS_OPTIONS)


@officer_bp.route("/passes/<int:pass_id>/edit", methods=["GET", "POST"])
@officer_required
def edit_pass(pass_id):
    existing = get_pass_by_id(pass_id)
    if not existing:
        flash("Pass not found.", "error")
        return redirect(url_for("officer.passes"))

    if request.method == "POST":
        form = _read_pass_form()
        errors = validate_pass_form(**form)
        if not errors and get_pass_by_number_for_other(form["pass_number"], pass_id):
            errors.append("Pass number already exists.")
        if errors:
            for message in errors:
                flash(message, "error")
            return render_template("officer_edit_pass.html", pass_id=pass_id, form=form,
                                   status_options=PASS_STATUS_OPTIONS)
        update_pass_record(pass_id, **form)
        flash("Pass updated successfully.", "success")
        return redirect(url_for("officer.passes"))

    form = {
        "pass_number": existing["pass_number"],
        "visitor_type": existing["visitor_type"],
        "visit_purpose": existing["visit_purpose"],
        "status": existing["status"] if existing["status"] in PASS_STATUS_OPTIONS else "Active",
    }
    return render_template("officer_edit_pass.html", pass_id=pass_id, form=form,
                           status_options=PASS_STATUS_OPTIONS)


@officer_bp.route("/passes/<int:pass_id>/delete", methods=["POST"])
@officer_required
def delete_pass_route(pass_id):
    result = delete_pass(pass_id)
    if result == "not_found":
        flash("Pass not found.", "error")
    elif result == "blocked":
        flash("This pass has pass requests or history and cannot be deleted. "
              "Set its status to Inactive instead.", "error")
    else:
        flash("Pass deleted successfully.", "success")
    return redirect(url_for("officer.passes"))


# ---------------------------------------------------------------- requests
@officer_bp.route("/requests", methods=["GET"])
@officer_required
def requests_page():
    return render_template("officer_requests.html", requests=get_review_pass_requests())


@officer_bp.route("/requests/<int:request_id>/approve", methods=["POST"])
@officer_required
def approve_request(request_id):
    ok, error = approve_pass_request(request_id)
    flash("Pass request approved." if ok else error, "success" if ok else "error")
    return redirect(url_for("officer.requests_page"))


@officer_bp.route("/requests/<int:request_id>/reject", methods=["POST"])
@officer_required
def reject_request(request_id):
    ok, error = reject_pass_request(request_id)
    flash("Pass request rejected." if ok else error, "success" if ok else "error")
    return redirect(url_for("officer.requests_page"))


# --------------------------------------------------------- pass processing
@officer_bp.route("/pass-processing", methods=["GET"])
@officer_required
def pass_processing():
    return render_template("officer_pass_processing.html",
                           requests=get_approved_pass_requests())


@officer_bp.route("/pass-processing/<int:request_id>/issue", methods=["POST"])
@officer_required
def issue_pass(request_id):
    ok, error = issue_pass_request(request_id)
    flash("Pass issued successfully." if ok else error, "success" if ok else "error")
    return redirect(url_for("officer.pass_processing"))


# ----------------------------------------------------------------- history
@officer_bp.route("/history", methods=["GET"])
@officer_required
def history():
    date_filter = request.args.get("date", "").strip()
    status_filter = request.args.get("status", "All Status").strip() or "All Status"
    return render_template(
        "officer_history.html",
        records=get_officer_pass_history(date_filter, status_filter),
        date_filter=date_filter,
        status_filter=status_filter,
        status_options=HISTORY_STATUS_OPTIONS,
    )
