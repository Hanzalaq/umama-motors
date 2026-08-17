from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from ..models import Enquiry, db
from ..services.auth import login_required
from ..services.security import validate_csrf

bp = Blueprint("admin_inquiries", __name__, url_prefix="/admin/inquiries")


@bp.route("/")
@login_required
def index():
    query = Enquiry.query
    status = request.args.get("status", "").strip()
    if status:
        query = query.filter(Enquiry.status == status)
    inquiries = query.order_by(Enquiry.created_at.desc()).all()
    return render_template(
        "admin/inquiries/list.html", inquiries=inquiries, status=status
    )


@bp.route("/<int:enquiry_id>", methods=["GET", "POST"])
@login_required
def detail(enquiry_id):
    enquiry = Enquiry.query.get_or_404(enquiry_id)
    if request.method == "POST":
        if not validate_csrf():
            abort(400)
        enquiry.status = request.form.get("status", enquiry.status)
        db.session.commit()
        flash("Enquiry updated.", "success")
        return redirect(url_for("admin_inquiries.index"))

    return render_template("admin/inquiries/detail.html", enquiry=enquiry)


@bp.post("/<int:enquiry_id>/delete")
@login_required
def delete(enquiry_id):
    if not validate_csrf():
        abort(400)
    enquiry = Enquiry.query.get_or_404(enquiry_id)
    db.session.delete(enquiry)
    db.session.commit()
    flash("Enquiry deleted.", "success")
    return redirect(url_for("admin_inquiries.index"))
