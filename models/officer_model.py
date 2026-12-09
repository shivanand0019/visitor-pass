"""Security Officer data helpers: dashboard, passes CRUD, request workflow."""
from datetime import date

from sqlalchemy import text

from models import db, delete_record, fetch_records, insert_record, update_record
from models.formatters import format_date, format_request_id, status_class, status_label

PASS_STATUS_OPTIONS = ["Active", "Inactive"]
STATUS_FILTER_OPTIONS = ["All Status", "Active", "Inactive"]
ALL_PURPOSES = "All Purposes"
REVIEWABLE_STATUSES = ("Pending", "Under Review")


def _count(query, params=None):
    row = fetch_records(query, params, fetch_one=True)
    return int(row["total"]) if row and row["total"] is not None else 0


def _decorate_request(row):
    row["request_code"] = format_request_id(row["id"])
    row["request_date_display"] = format_date(row.get("request_date"))
    row["status_label"] = status_label(row.get("status"))
    row["status_class"] = status_class(row.get("status"))
    return row


# ---------------------------------------------------------------- dashboard
def get_officer_dashboard_stats():
    return {
        "total_passes": _count("SELECT COUNT(*) AS total FROM passes"),
        "available_passes": _count(
            "SELECT COUNT(*) AS total FROM passes WHERE status = 'Available'"
        ),
        "pending_requests": _count(
            "SELECT COUNT(*) AS total FROM pass_requests WHERE status = 'Pending'"
        ),
        "active_passes": _count(
            "SELECT COUNT(*) AS total FROM passes WHERE status = 'Active'"
        ),
    }


def get_recent_pass_requests(limit=5):
    rows = fetch_records(
        "SELECT pr.id, pr.request_date, pr.status, u.name AS visitor_name, "
        "p.pass_number "
        "FROM pass_requests pr "
        "JOIN users u ON u.id = pr.visitor_id "
        "JOIN passes p ON p.id = pr.pass_id "
        "ORDER BY pr.request_date DESC, pr.id DESC "
        "LIMIT :limit",
        {"limit": int(limit)},
    )
    return [_decorate_request(r) for r in rows]


# ------------------------------------------------------------- pass create
def validate_pass_form(pass_number, visitor_type, visit_purpose, status):
    errors = []
    if not pass_number:
        errors.append("Pass number is required.")
    if not visitor_type:
        errors.append("Visitor type is required.")
    if not visit_purpose:
        errors.append("Visit purpose is required.")
    if not status:
        errors.append("Status is required.")
    elif status not in PASS_STATUS_OPTIONS:
        errors.append("Please select a valid status.")
    return errors


def get_pass_by_number(pass_number):
    return fetch_records(
        "SELECT id, pass_number, visitor_type, visit_purpose, status FROM passes "
        "WHERE LOWER(pass_number) = LOWER(:pass_number) LIMIT 1",
        {"pass_number": pass_number},
        fetch_one=True,
    )


def insert_pass_record(pass_number, visitor_type, visit_purpose, status):
    return insert_record(
        "INSERT INTO passes (pass_number, visitor_type, visit_purpose, status) "
        "VALUES (:pass_number, :visitor_type, :visit_purpose, :status)",
        {
            "pass_number": pass_number,
            "visitor_type": visitor_type,
            "visit_purpose": visit_purpose,
            "status": status,
        },
    )


# --------------------------------------------------------------- pass list
def _is_all(value, all_label):
    return not value or value.lower() in ("all", all_label.lower())


def get_pass_records(pass_number_search="", visitor_type_search="",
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
    query += " ORDER BY id DESC"
    rows = fetch_records(query, params)
    for row in rows:
        row["status_class"] = status_class(row["status"])
    return rows


def get_visit_purpose_filter_options():
    rows = fetch_records(
        "SELECT DISTINCT visit_purpose FROM passes "
        "WHERE visit_purpose IS NOT NULL AND visit_purpose <> '' "
        "ORDER BY visit_purpose"
    )
    return [ALL_PURPOSES] + [r["visit_purpose"] for r in rows]


# ------------------------------------------------------- pass edit/delete
def get_pass_by_id(pass_id):
    return fetch_records(
        "SELECT id, pass_number, visitor_type, visit_purpose, status FROM passes "
        "WHERE id = :id",
        {"id": pass_id},
        fetch_one=True,
    )


def get_pass_by_number_for_other(pass_number, pass_id):
    return fetch_records(
        "SELECT id FROM passes WHERE LOWER(pass_number) = LOWER(:pass_number) "
        "AND id <> :id LIMIT 1",
        {"pass_number": pass_number, "id": pass_id},
        fetch_one=True,
    )


def update_pass_record(pass_id, pass_number, visitor_type, visit_purpose, status):
    return update_record(
        "UPDATE passes SET pass_number = :pass_number, visitor_type = :visitor_type, "
        "visit_purpose = :visit_purpose, status = :status WHERE id = :id",
        {
            "id": pass_id,
            "pass_number": pass_number,
            "visitor_type": visitor_type,
            "visit_purpose": visit_purpose,
            "status": status,
        },
    )


def pass_has_workflow(pass_id):
    requests = _count(
        "SELECT COUNT(*) AS total FROM pass_requests WHERE pass_id = :id", {"id": pass_id}
    )
    history = _count(
        "SELECT COUNT(*) AS total FROM pass_history WHERE pass_id = :id", {"id": pass_id}
    )
    return requests > 0 or history > 0


def delete_pass(pass_id):
    """Return 'not_found', 'blocked', or 'deleted'."""
    if not get_pass_by_id(pass_id):
        return "not_found"
    if pass_has_workflow(pass_id):
        return "blocked"
    delete_record("DELETE FROM passes WHERE id = :id", {"id": pass_id})
    return "deleted"


# --------------------------------------------------------- request workflow
def _workflow_rows(statuses):
    placeholders = ", ".join(f":s{i}" for i in range(len(statuses)))
    params = {f"s{i}": s for i, s in enumerate(statuses)}
    rows = fetch_records(
        "SELECT pr.id, pr.request_date, pr.status, u.name AS visitor_name, "
        "p.pass_number "
        "FROM pass_requests pr "
        "JOIN users u ON u.id = pr.visitor_id "
        "JOIN passes p ON p.id = pr.pass_id "
        f"WHERE pr.status IN ({placeholders}) "
        "ORDER BY pr.request_date ASC, pr.id ASC",
        params,
    )
    return [_decorate_request(r) for r in rows]


def get_review_pass_requests():
    return _workflow_rows(REVIEWABLE_STATUSES)


def get_approved_pass_requests():
    return _workflow_rows(("Approved",))


def get_pass_request_by_id(request_id):
    return fetch_records(
        "SELECT id, visitor_id, pass_id, request_date, status FROM pass_requests "
        "WHERE id = :id",
        {"id": request_id},
        fetch_one=True,
    )


REQUEST_NOT_FOUND = "Pass request not found."
REQUEST_COMPLETED = "Completed pass requests cannot be modified."
REQUEST_NOT_REVIEWABLE = "Only pending or under review requests can be approved or rejected."
REQUEST_NOT_APPROVED = "Only approved requests can be issued."


def _set_review_status(request_id, new_status):
    """Return (ok, message-or-None)."""
    req = get_pass_request_by_id(request_id)
    if not req:
        return False, REQUEST_NOT_FOUND
    if req["status"] == "Completed":
        return False, REQUEST_COMPLETED
    if req["status"] not in REVIEWABLE_STATUSES:
        return False, REQUEST_NOT_REVIEWABLE
    changed = update_record(
        "UPDATE pass_requests SET status = :new_status "
        "WHERE id = :id AND status IN ('Pending', 'Under Review')",
        {"new_status": new_status, "id": request_id},
    )
    if not changed:
        return False, REQUEST_NOT_REVIEWABLE
    return True, None


def approve_pass_request(request_id):
    return _set_review_status(request_id, "Approved")


def reject_pass_request(request_id):
    return _set_review_status(request_id, "Rejected")


def issue_pass_request(request_id):
    """Approved -> Completed, plus a Completed pass_history row (one transaction)."""
    req = get_pass_request_by_id(request_id)
    if not req:
        return False, REQUEST_NOT_FOUND
    if req["status"] == "Completed":
        return False, REQUEST_COMPLETED
    if req["status"] != "Approved":
        return False, REQUEST_NOT_APPROVED
    try:
        result = db.session.execute(
            text("UPDATE pass_requests SET status = 'Completed' "
                 "WHERE id = :id AND status = 'Approved'"),
            {"id": request_id},
        )
        if result.rowcount == 0:
            db.session.rollback()
            return False, REQUEST_NOT_APPROVED
        db.session.execute(
            text("INSERT INTO pass_history (request_id, pass_id, visitor_id, status, "
                 "processed_date) VALUES (:request_id, :pass_id, :visitor_id, "
                 "'Completed', :processed_date)"),
            {
                "request_id": req["id"],
                "pass_id": req["pass_id"],
                "visitor_id": req["visitor_id"],
                "processed_date": date.today(),
            },
        )
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise
    return True, None
