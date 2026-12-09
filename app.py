"""Visitor Pass Management System - Flask entry point.

Thin entry point: loads configuration, binds the shared database object,
and registers the controller Blueprints. No route handlers live here.
"""
import os
from urllib.parse import quote_plus

from flask import Flask
from dotenv import load_dotenv

from models import db
from controllers.main_controller import main_bp
from controllers.db_controller import db_bp
from controllers.auth_controller import auth_bp
from controllers.dashboard_controller import dashboard_bp
from controllers.officer_controller import officer_bp
from controllers.visitor_controller import visitor_bp

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))

def build_database_uri():
    """Build the SQLAlchemy URI, URL-encoding the user and password."""
    user = quote_plus(os.environ.get("MYSQL_USER") or "root")
    password = quote_plus(os.environ.get("MYSQL_PASSWORD", ""))
    host = os.environ.get("MYSQL_HOST", "localhost")
    port = os.environ.get("MYSQL_PORT", "3306")
    database = os.environ.get("MYSQL_DB", "visitor_pass_db")
    return f"mysql+pymysql://{user}:{password}@{host}:{port}/{database}"


app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, "templates"),
    static_folder=os.path.join(BASE_DIR, "static"),
)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "visitor-pass-dev-secret-key")
app.config["SQLALCHEMY_DATABASE_URI"] = build_database_uri()
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {"pool_pre_ping": True}

# Bind the shared database object to this app
db.init_app(app)

# Register Blueprints
app.register_blueprint(main_bp)
app.register_blueprint(db_bp)
app.register_blueprint(auth_bp)
app.register_blueprint(dashboard_bp)
app.register_blueprint(officer_bp)
app.register_blueprint(visitor_bp)



if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5001)),
        debug=False
    )