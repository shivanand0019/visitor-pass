from flask import Blueprint, redirect, url_for

main_bp = Blueprint("main", __name__)


@main_bp.route("/", methods=["GET"])
def index():
    # Task 2 returned plain text here; since Task 5 the root sends users to login.
    return redirect(url_for("auth.login"))
