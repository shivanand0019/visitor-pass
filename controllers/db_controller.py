from flask import Blueprint, jsonify

from models import db, execute_query

db_bp = Blueprint("database", __name__)


@db_bp.route("/test-db", methods=["GET"])
def test_db():
    try:
        execute_query("SELECT 1", commit=False)
        return jsonify({"status": "success", "message": "Database Connected"}), 200
    except Exception as exc:  # any database or driver error
        try:
            db.session.rollback()
        except Exception:
            pass
        return jsonify({
            "status": "error",
            "message": "Database Connection Failed",
            "detail": str(exc),
        }), 500
