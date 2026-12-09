"""Session login and role-check helpers for protected routes."""
from functools import wraps

from flask import redirect, session, url_for

ROLE_OFFICER = "Security Officer"
ROLE_VISITOR = "Visitor"


def is_logged_in():
    return "user_id" in session


def is_security_officer():
    return is_logged_in() and session.get("role") == ROLE_OFFICER


def is_visitor():
    return is_logged_in() and session.get("role") == ROLE_VISITOR


def officer_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if not is_logged_in():
            return redirect(url_for("auth.login"))
        if not is_security_officer():
            if is_visitor():
                return redirect(url_for("dashboard.visitor_dashboard"))
            return redirect(url_for("auth.login"))
        return view(*args, **kwargs)
    return wrapper


def visitor_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if not is_logged_in():
            return redirect(url_for("auth.login"))
        if not is_visitor():
            if is_security_officer():
                return redirect(url_for("dashboard.officer_dashboard"))
            return redirect(url_for("auth.login"))
        return view(*args, **kwargs)
    return wrapper
