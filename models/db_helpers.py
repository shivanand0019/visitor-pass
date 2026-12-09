"""Reusable SQL helpers that run through the shared db session.

All values are passed as bound parameters (":name" placeholders) -
never concatenate user input into SQL strings.
"""
from sqlalchemy import text

from models import db


def execute_query(query, params=None, commit=True):
    """Run any SQL statement. Commits by default; returns affected row count."""
    try:
        result = db.session.execute(text(query), params or {})
        if commit:
            db.session.commit()
        return result.rowcount
    except Exception:
        db.session.rollback()
        raise


def insert_record(query, params=None):
    """Insert a row and commit. Returns the new row id."""
    try:
        result = db.session.execute(text(query), params or {})
        db.session.commit()
        return result.lastrowid
    except Exception:
        db.session.rollback()
        raise


def update_record(query, params=None):
    """Update rows and commit. Returns the number of affected rows."""
    try:
        result = db.session.execute(text(query), params or {})
        db.session.commit()
        return result.rowcount
    except Exception:
        db.session.rollback()
        raise


def delete_record(query, params=None):
    """Delete rows and commit. Returns the number of affected rows."""
    try:
        result = db.session.execute(text(query), params or {})
        db.session.commit()
        return result.rowcount
    except Exception:
        db.session.rollback()
        raise


def fetch_records(query, params=None, fetch_one=False):
    """Run a read query. Returns a list of dicts, or one dict/None if fetch_one."""
    try:
        result = db.session.execute(text(query), params or {})
        rows = [dict(row) for row in result.mappings().all()]
        if fetch_one:
            return rows[0] if rows else None
        return rows
    except Exception:
        db.session.rollback()
        raise
