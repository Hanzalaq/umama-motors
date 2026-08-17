from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from ..models import Lead, db
from ..services.auth import login_required
from ..services.security import validate_csrf

bp = Blueprint("admin_leads", __name__, url_prefix="/admin/leads")


@bp.route("/")
@login_required
def index():
    query = Lead.query
    status = request.args.get("status", "").strip()
    q = request.args.get("q", "").strip()
    if status:
        query = query.filter(Lead.status == status)
    if q:
        like = f"%{q}%"
        query = query.filter(
            db.or_(
                Lead.name.ilike(like),
                Lead.phone.ilike(like),
                Lead.email.ilike(like),
            )
        )
    leads = query.order_by(Lead.created_at.desc()).all()
    return render_template(
        "admin/leads/list.html", leads=leads, status=status, q=q
    )


@bp.route("/<int:lead_id>", methods=["GET", "POST"])
@login_required
def detail(lead_id):
    lead = Lead.query.get_or_404(lead_id)
    if request.method == "POST":
        if not validate_csrf():
            abort(400)
        lead.status = request.form.get("status", lead.status)
        lead.notes = request.form.get("notes", "").strip() or None
        follow_up = request.form.get("follow_up_date", "").strip()
        lead.follow_up_date = None
        if follow_up:
            try:
                lead.follow_up_date = __import__("datetime").datetime.strptime(
                    follow_up, "%Y-%m-%d"
                ).date()
            except ValueError:
                pass
        db.session.commit()
        flash("Lead updated.", "success")
        return redirect(url_for("admin_leads.detail", lead_id=lead.id))

    return render_template("admin/leads/detail.html", lead=lead)


@bp.post("/<int:lead_id>/delete")
@login_required
def delete(lead_id):
    if not validate_csrf():
        abort(400)
    lead = Lead.query.get_or_404(lead_id)
    db.session.delete(lead)
    db.session.commit()
    flash("Lead deleted.", "success")
    return redirect(url_for("admin_leads.index"))
