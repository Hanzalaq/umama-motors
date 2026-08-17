from flask import Blueprint, redirect, render_template, request, session, url_for

from ..models import AdminUser, db
from ..services.security import validate_csrf

bp = Blueprint("admin_auth", __name__, url_prefix="/admin")


@bp.route("/login", methods=["GET", "POST"])
def login():
    if "admin_user_id" in session:
        return redirect(url_for("admin_dashboard.index"))

    error = None
    if request.method == "POST":
        if not validate_csrf():
            error = "Invalid form token. Please refresh and try again."
        else:
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "")
            user = AdminUser.query.filter_by(email=email).first()
            if user is None or not user.check_password(password):
                error = "Invalid email or password."
            elif not user.is_active:
                error = "This account has been deactivated."
            else:
                session.clear()
                session["admin_user_id"] = user.id
                session["admin_user_name"] = user.name
                return redirect(url_for("admin_dashboard.index"))

    return render_template("admin/auth/login.html", error=error)


@bp.post("/logout")
def logout():
    if not validate_csrf():
        return redirect(url_for("admin_auth.login"))
    session.clear()
    return redirect(url_for("admin_auth.login"))
