from flask import (
    Blueprint,
    abort,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)

from ..models import Enquiry, Lead, Media, Vehicle, db
from ..services.security import validate_csrf

bp = Blueprint("main", __name__)


def _distinct(column):
    rows = db.session.query(column).distinct().order_by(column).all()
    return [row[0] for row in rows if row[0]]


def apply_filters(query, args):
    def s(key):
        value = args.get(key, "").strip()
        return value or None

    def n(key):
        value = s(key)
        if not value:
            return None
        try:
            return int(value)
        except ValueError:
            return None

    brand = s("brand")
    model = s("model")
    if brand:
        query = query.filter(Vehicle.brand.ilike(brand))
    if model:
        query = query.filter(Vehicle.model.ilike(model))

    body_type = s("body_type")
    if body_type:
        query = query.filter(Vehicle.body_type == body_type)
    fuel_type = s("fuel_type")
    if fuel_type:
        query = query.filter(Vehicle.fuel_type == fuel_type)
    transmission = s("transmission")
    if transmission:
        query = query.filter(Vehicle.transmission == transmission)
    status = s("status")
    if status:
        query = query.filter(Vehicle.status == status)

    min_price, max_price = n("min_price"), n("max_price")
    if min_price:
        query = query.filter(Vehicle.selling_price >= min_price)
    if max_price:
        query = query.filter(Vehicle.selling_price <= max_price)

    min_year, max_year = n("min_year"), n("max_year")
    if min_year:
        query = query.filter(Vehicle.year >= min_year)
    if max_year:
        query = query.filter(Vehicle.year <= max_year)

    min_km, max_km = n("min_km"), n("max_km")
    if min_km:
        query = query.filter(Vehicle.km_driven >= min_km)
    if max_km:
        query = query.filter(Vehicle.km_driven <= max_km)

    owners = n("owners")
    if owners:
        query = query.filter(Vehicle.owners == owners)

    seats = n("seats")
    if seats:
        query = query.filter(Vehicle.seating_capacity == seats)

    for feature in request.args.getlist("feature"):
        if feature:
            query = query.filter(Vehicle.features.like(f'%"{feature}"%'))

    return query


@bp.route("/")
def index():
    featured = (
        Vehicle.query.filter(
            Vehicle.status.in_(["available", "reserved"]), Vehicle.featured.is_(True)
        )
        .order_by(Vehicle.created_at.desc())
        .limit(6)
        .all()
    )
    latest = (
        Vehicle.query.filter(Vehicle.status.in_(["available", "reserved"]))
        .order_by(Vehicle.created_at.desc())
        .limit(8)
        .all()
    )
    showroom_video = (
        Media.query.filter_by(category="showroom_video", is_active=True)
        .order_by(Media.position.asc())
        .first()
    )
    gallery = (
        Media.query.filter_by(category="showroom_gallery", is_active=True)
        .order_by(Media.position.asc())
        .all()
    )
    return render_template(
        "public/index.html",
        featured=featured,
        latest=latest,
        showroom_video=showroom_video,
        gallery=gallery,
    )


@bp.route("/inventory")
def inventory():
    query = Vehicle.query.filter(
        Vehicle.status.in_(["available", "reserved", "sold"])
    )
    query = apply_filters(query, request.args)
    vehicles = query.order_by(Vehicle.year.desc()).all()

    return render_template(
        "public/inventory.html",
        vehicles=vehicles,
        brands=_distinct(Vehicle.brand),
        models=_distinct(Vehicle.model),
        selected=request.args,
    )


@bp.route("/vehicle/<int:vehicle_id>")
def vehicle_detail(vehicle_id):
    vehicle = Vehicle.query.get_or_404(vehicle_id)
    related = (
        Vehicle.query.filter(
            Vehicle.status.in_(["available", "reserved"]),
            Vehicle.body_type == vehicle.body_type,
            Vehicle.id != vehicle.id,
        )
        .limit(3)
        .all()
    )
    return render_template(
        "public/vehicle_detail.html", vehicle=vehicle, related=related
    )


@bp.route("/enquiry", methods=["POST"])
def enquiry():
    if not validate_csrf():
        abort(400)
    name = request.form.get("name", "").strip()
    phone = request.form.get("phone", "").strip()
    email = request.form.get("email", "").strip() or None
    message = request.form.get("message", "").strip()
    vehicle_id = request.form.get("vehicle_id", "").strip() or None

    if not name or not phone or not message:
        flash("Please provide your name, phone number and a short message.", "error")
        return redirect(request.referrer or url_for("main.index"))

    vehicle = None
    if vehicle_id:
        vehicle = Vehicle.query.get(int(vehicle_id))

    enquiry = Enquiry(
        name=name, phone=phone, email=email, message=message,
        vehicle_id=vehicle.id if vehicle else None, status="Open",
    )
    db.session.add(enquiry)
    db.session.flush()

    lead = Lead(
        name=name, phone=phone, email=email, source="Website",
        requirement=message,
        interested_vehicle_id=vehicle.id if vehicle else None,
        status="New",
    )
    db.session.add(lead)
    db.session.flush()
    enquiry.lead_id = lead.id
    db.session.commit()

    flash("Thank you! Our team will contact you shortly.", "success")
    if vehicle:
        return redirect(url_for("main.vehicle_detail", vehicle_id=vehicle.id))
    return redirect(url_for("main.index"))


@bp.route("/contact")
def contact():
    return render_template("public/contact.html")
