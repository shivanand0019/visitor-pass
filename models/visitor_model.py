"""Visitor data helpers: dashboard, browse passes, pass requests."""
from datetime import date

from models import fetch_records, insert_record
from models.formatters import format_date, status_class, status_label
from models.officer_model import ALL_PURPOSES, _is_all

ACTIVE_REQUEST_STATUSES = ("Pending", "Under Review", "Approved")
APPLYABLE_PASS_STATUSES = ("Active", "Available")


def _count(query, params):
    row = fetch_records(query, params, fetch_one=True)
    return int(row["total"]) if row and row["total"] is not None else 0


def _decorate(row):
    row["request_date_display"] = format_date(row.get("request_date"))
    row["status_label"] = status_label(row.get("status"))
    row["status_class"] = status_class(row.get("status"))
    return row


# ---------------------------------------------------------------- dashboard
def get_visitor_dashboard_stats(visitor_id):
    base = "SELECT COUNT(*) AS total FROM pass_requests WHERE visitor_id = :vid"
    p = {"vid": visitor_id}
    return {
        "total_requests": _count(base, p),
        "approved_requests": _count(base + " AND status = 'Approved'", p),
        "completed_requests": _count(base + " AND status = 'Completed'", p),
        "active_requests": _count(
            base + " AND status IN ('Pending', 'Under Review', 'Approved')", p
        ),
    }


def get_current_pass_request_status(visitor_id):
    rows = fetch_records(
        "SELECT pr.id, pr.request_date, pr.status, p.pass_number "
        "FROM pass_requests pr JOIN passes p ON p.id = pr.pass_id "
        "WHERE pr.visitor_id = :vid "
        "AND pr.status IN ('Pending', 'Under Review', 'Approved') "
        "ORDER BY pr.request_date DESC, pr.id DESC",
        {"vid": visitor_id},
    )
    return [_decorate(r) for r in rows]


# ------------------------------------------------------------ browse passes
def _active_requested_pass_ids(visitor_id):
    rows = fetch_records(
        "SELECT DISTINCT pass_id FROM pass_requests WHERE visitor_id = :vid "
        "AND status IN ('Pending', 'Under Review', 'Approved')",
        {"vid": visitor_id},
    )
    return {r["pass_id"] for r in rows}


def get_browse_pass_records(visitor_id, pass_number_search="", visitor_type_search="",
                            status_filter="", purpose_filter=""):
    query = ("SELECT id, pass_number, visitor_type, visit_purpose, status "
             "FROM passes WHERE 1 = 1")
    params = {}
    if pass_number_search:
        query += " AND pass_number LIKE :pass_number"
        params["pass_number"] = f"%{pass_number_search}%"
    if visitor_type_search:
        query += " AND visitor_type LIKE :visitor_type"
        params["visitor_type"] = f"%{visitor_type_search}%"
    if not _is_all(status_filter, "All Status"):
        query += " AND status = :status"
        params["status"] = status_filter
    if not _is_all(purpose_filter, ALL_PURPOSES):
        query += " AND visit_purpose = :purpose"
        params["purpose"] = purpose_filter
    query += " ORDER BY pass_number ASC"

    requested = _active_requested_pass_ids(visitor_id)
    rows = fetch_records(query, params)
    for row in rows:
        row["status_class"] = status_class(row["status"])
        row["is_requested"] = row["id"] in requested
        row["can_apply"] = (row["status"] in APPLYABLE_PASS_STATUSES
                            and not row["is_requested"])
    return rows


def get_passes_for_apply_select(visitor_id):
    return fetch_records(
        "SELECT p.id, p.pass_number, p.visitor_type, p.visit_purpose FROM passes p "
        "WHERE p.status IN ('Active', 'Available') "
        "AND p.id NOT IN (SELECT pr.pass_id FROM pass_requests pr "
        "  WHERE pr.visitor_id = :vid "
        "  AND pr.status IN ('Pending', 'Under Review', 'Approved')) "
        "ORDER BY p.pass_number ASC",
        {"vid": visitor_id},
    )


# ------------------------------------------------------------ pass requests
def validate_pass_request_form(visitor_id, pass_id):
    """Return a list of error messages (empty when valid)."""
    if not pass_id:
        return ["Pass is required."]
    try:
        pass_id = int(pass_id)
    except (TypeError, ValueError):
        return ["Please select a valid pass."]
    selected = fetch_records(
        "SELECT id, status FROM passes WHERE id = :id", {"id": pass_id}, fetch_one=True
    )
    if not selected:
        return ["Please select a valid pass."]
    if selected["status"] not in APPLYABLE_PASS_STATUSES:
        return ["This pass is not available for requests."]
    if pass_id in _active_requested_pass_ids(visitor_id):
        return ["You already have an active request for this pass."]
    return []


def insert_pass_request(visitor_id, pass_id):
    return insert_record(
        "INSERT INTO pass_requests (visitor_id, pass_id, request_date, status) "
        "VALUES (:vid, :pid, :request_date, 'Pending')",
        {"vid": visitor_id, "pid": int(pass_id), "request_date": date.today()},
    )


def get_visitor_applications(visitor_id):
    rows = fetch_records(
        "SELECT pr.id, pr.request_date, pr.status, p.pass_number "
        "FROM pass_requests pr JOIN passes p ON p.id = pr.pass_id "
        "WHERE pr.visitor_id = :vid "
        "ORDER BY pr.request_date DESC, pr.id DESC",
        {"vid": visitor_id},
    )
    return [_decorate(r) for r in rows]
