from flask import Blueprint, render_template

from ..models import Enquiry, Lead, Vehicle, db
from ..services.auth import login_required

bp = Blueprint("admin_dashboard", __name__, url_prefix="/admin")


@bp.route("/")
@login_required
def index():
    total_vehicles = Vehicle.query.count()
    available = Vehicle.query.filter_by(status="available").count()
    reserved = Vehicle.query.filter_by(status="reserved").count()
    sold = Vehicle.query.filter_by(status="sold").count()
    drafts = Vehicle.query.filter_by(status="draft").count()

    total_leads = Lead.query.count()
    new_leads = Lead.query.filter_by(status="New").count()
    converted = Lead.query.filter_by(status="Converted").count()
    open_enquiries = Enquiry.query.filter_by(status="Open").count()

    status_counts = dict(
        db.session.query(Lead.status, db.func.count(Lead.id)).group_by(
            Lead.status
        ).all()
    )
    for status in ("New", "Contacted", "Follow-up", "Qualified",
                   "Visit Scheduled", "Negotiation", "Converted", "Lost"):
        status_counts.setdefault(status, 0)

    recent_leads = Lead.query.order_by(Lead.created_at.desc()).limit(6).all()
    recent_enquiries = (
        Enquiry.query.order_by(Enquiry.created_at.desc()).limit(6).all()
    )
    recent_vehicles = Vehicle.query.order_by(Vehicle.created_at.desc()).limit(6).all()

    return render_template(
        "admin/dashboard/index.html",
        counts={
            "total_vehicles": total_vehicles,
            "available": available,
            "reserved": reserved,
            "sold": sold,
            "drafts": drafts,
            "total_leads": total_leads,
            "new_leads": new_leads,
            "converted": converted,
            "open_enquiries": open_enquiries,
        },
        status_counts=status_counts,
        recent_leads=recent_leads,
        recent_enquiries=recent_enquiries,
        recent_vehicles=recent_vehicles,
    )
