"""Model package: shared SQLAlchemy object and database helpers."""
from flask_sqlalchemy import SQLAlchemy

# Shared database object, bound to the app in app.py via db.init_app(app)
db = SQLAlchemy()

from models.db_helpers import (  # noqa: E402  (db must exist first)
    execute_query,
    insert_record,
    update_record,
    delete_record,
    fetch_records,
)

__all__ = [
    "db",
    "execute_query",
    "insert_record",
    "update_record",
    "delete_record",
    "fetch_records",
]
