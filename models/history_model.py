"""Pass request history for officers (all visitors) and visitors (own rows)."""
from datetime import datetime

from models import fetch_records
from models.formatters import format_date, status_class, status_label

HISTORY_STATUS_OPTIONS = [
    "All Status", "Pending", "Under Review", "Approved", "Rejected", "Completed",
]
EM_DASH = "—"


def _valid_date(value):
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except (TypeError, ValueError):
        return None


def _history(date_filter, status_filter, visitor_id=None):
    query = (
        "SELECT pr.id, pr.request_date, pr.status, p.pass_number, "
        "u.name AS visitor_name, ph.processed_date "
        "FROM pass_requests pr "
        "JOIN passes p ON p.id = pr.pass_id "
        "JOIN users u ON u.id = pr.visitor_id "
        "LEFT JOIN (SELECT request_id, MAX(processed_date) AS processed_date "
        "           FROM pass_history WHERE status = 'Completed' "
        "           GROUP BY request_id) ph ON ph.request_id = pr.id "
        "WHERE 1 = 1"
    )
    params = {}
    if visitor_id is not None:
        query += " AND pr.visitor_id = :vid"
        params["vid"] = visitor_id
    parsed = _valid_date(date_filter)
    if parsed:
        query += " AND pr.request_date = :request_date"
        params["request_date"] = parsed
    if status_filter and status_filter.lower() not in ("all", "all status"):
        query += " AND pr.status = :status"
        params["status"] = status_filter
    query += " ORDER BY pr.request_date DESC, pr.id DESC"

    rows = fetch_records(query, params)
    for row in rows:
        row["request_date_display"] = format_date(row["request_date"])
        if row["status"] == "Completed" and row.get("processed_date"):
            row["processed_date_display"] = format_date(row["processed_date"])
        else:
            row["processed_date_display"] = EM_DASH
        row["status_label"] = status_label(row["status"])
        row["status_class"] = status_class(row["status"])
    return rows


def get_officer_pass_history(date_filter="", status_filter=""):
    return _history(date_filter, status_filter)


def get_visitor_pass_history(visitor_id, date_filter="", status_filter=""):
    return _history(date_filter, status_filter, visitor_id=visitor_id)
