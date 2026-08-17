from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from ..services.auth import login_required
from ..services.security import validate_csrf
from ..services.settings import get_group_settings, set_settings

bp = Blueprint("admin_settings", __name__, url_prefix="/admin/settings")

BUSINESS_FIELDS = (
    "business_name", "tagline", "logo", "about_text", "phone",
    "whatsapp", "email", "address", "business_hours",
    "facebook", "instagram", "linkedin", "twitter",
)

SHOWROOM_FIELDS = (
    "showroom_address", "maps_embed_url", "business_hours",
)


@bp.route("/business", methods=["GET", "POST"])
@login_required
def business():
    if request.method == "POST":
        if not validate_csrf():
            abort(400)
        values = {
            field: request.form.get(field, "").strip()
            for field in BUSINESS_FIELDS
        }
        set_settings("business", values)
        flash("Business settings saved.", "success")
        return redirect(url_for("admin_settings.business"))

    return render_template(
        "admin/settings/business.html",
        values=get_group_settings("business"),
    )


@bp.route("/showroom", methods=["GET", "POST"])
@login_required
def showroom():
    if request.method == "POST":
        if not validate_csrf():
            abort(400)
        values = {
            field: request.form.get(field, "").strip()
            for field in SHOWROOM_FIELDS
        }
        set_settings("showroom", values)
        flash("Showroom settings saved.", "success")
        return redirect(url_for("admin_settings.showroom"))

    return render_template(
        "admin/settings/showroom.html",
        values=get_group_settings("showroom"),
    )
