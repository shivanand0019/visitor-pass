from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from markupsafe import Markup

from models.user_model import (
    ROLE_OFFICER,
    authenticate_user,
    create_visitor,
    get_user_by_email,
)

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    form = {"name": "", "email": "", "mobile_number": ""}
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        mobile_number = request.form.get("mobile_number", "").strip()
        form = {"name": name, "email": email, "mobile_number": mobile_number}

        if not name or not email or not password or not mobile_number:
            flash("All fields are required.", "error")
        elif "@" not in email:
            flash("Please enter a valid email address.", "error")
        elif get_user_by_email(email):
            flash("Email already registered.", "error")
        else:
            create_visitor(name, email, password, mobile_number)
            flash(Markup("Registration successful. Please <strong>login</strong> to continue."),
                  "success")
            form = {"name": "", "email": "", "mobile_number": ""}
    return render_template("register.html", form=form)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    email = ""
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        if not email or not password:
            flash("Email and password are required.", "error")
            return render_template("login.html", email=email)

        user = authenticate_user(email, password)
        if not user:
            flash("Invalid email or password.", "error")
            return render_template("login.html", email=email)

        session.clear()
        session["user_id"] = user["id"]
        session["user_name"] = user["name"]
        session["role"] = user["role"]
        if user["role"] == ROLE_OFFICER:
            return redirect(url_for("dashboard.officer_dashboard"))
        return redirect(url_for("dashboard.visitor_dashboard"))
    return render_template("login.html", email=email)


@auth_bp.route("/logout", methods=["GET"])
def logout():
    session.clear()
    session.modified = True
    return redirect(url_for("auth.login"))
