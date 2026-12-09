"""Small display helpers shared by the model modules."""
from datetime import date, datetime


def format_date(value):
    """Return YYYY-MM-DD for date/datetime/strings, or '' for empty."""
    if not value:
        return ""
    if isinstance(value, (date, datetime)):
        return value.strftime("%Y-%m-%d")
    return str(value)[:10]


def status_label(status):
    """Readable status, e.g. 'under review' -> 'Under Review'."""
    return " ".join(part.capitalize() for part in str(status or "").replace("_", " ").split())


def status_class(status):
    """CSS-friendly status, e.g. 'Under Review' -> 'under-review'."""
    return "-".join(str(status or "").replace("_", " ").lower().split())


def format_request_id(request_id):
    return f"REQ-{int(request_id):03d}"
