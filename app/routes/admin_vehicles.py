from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from ..models import Vehicle, VehicleImage, db
from ..services.auth import login_required
from ..services.images import save_image
from ..services.security import validate_csrf

bp = Blueprint("admin_vehicles", __name__, url_prefix="/admin/vehicles")

SCALAR_FIELDS = (
    "stock_id", "brand", "model", "variant", "year", "registration_year",
    "registration_location", "body_type", "status", "selling_price",
    "list_price", "km_driven", "owners", "condition", "fuel_type",
    "engine_type", "displacement", "power", "torque", "transmission",
    "drive_type", "exterior_color", "interior_color", "seating_capacity",
    "doors",
)


def _read_vehicle_form(vehicle=None):
    data = {}
    for field in SCALAR_FIELDS:
        data[field] = request.form.get(field, "").strip()
    for field in ("year", "registration_year", "selling_price", "list_price",
                  "km_driven", "owners", "seating_capacity", "doors",
                  "displacement"):
        if data.get(field) == "":
            data[field] = None
        else:
            try:
                data[field] = int(data[field])
            except ValueError:
                data[field] = None
    data["featured"] = request.form.get("featured") == "on"
    data["price_fixed"] = request.form.get("price_fixed") == "on"
    data["description"] = request.form.get("description", "").strip()
    data["financing_note"] = request.form.get("financing_note", "").strip() or None
    data["features"] = request.form.getlist("features")
    if vehicle is not None:
        data["created_at"] = vehicle.created_at
        data["updated_at"] = vehicle.updated_at
    return data


def _apply_images(vehicle, images, image_urls):
    added = 0
    for file in images:
        filename = save_image(file)
        if not filename:
            continue
        db.session.add(
            VehicleImage(
                vehicle_id=vehicle.id,
                filename=filename,
                is_primary=(vehicle.images.count() == 0 and added == 0),
                position=vehicle.images.count() + added,
            )
        )
        added += 1
    for url in image_urls:
        url = url.strip()
        if not url:
            continue
        if not url.startswith(("http://", "https://")):
            continue
        db.session.add(
            VehicleImage(
                vehicle_id=vehicle.id,
                filename=url,
                is_primary=(vehicle.images.count() == 0 and added == 0),
                position=vehicle.images.count() + added,
            )
        )
        added += 1


@bp.route("/")
@login_required
def index():
    query = Vehicle.query
    q = request.args.get("q", "").strip()
    status = request.args.get("status", "").strip()
    if q:
        like = f"%{q}%"
        query = query.filter(
            db.or_(
                Vehicle.brand.ilike(like),
                Vehicle.model.ilike(like),
                Vehicle.stock_id.ilike(like),
            )
        )
    if status:
        query = query.filter(Vehicle.status == status)
    vehicles = query.order_by(Vehicle.created_at.desc()).all()
    return render_template(
        "admin/vehicles/list.html", vehicles=vehicles, q=q, status=status
    )


@bp.route("/new", methods=["GET", "POST"])
@login_required
def new():
    if request.method == "POST":
        if not validate_csrf():
            abort(400)
        vehicle = Vehicle(**_read_vehicle_form())
        db.session.add(vehicle)
        db.session.flush()
        _apply_images(
            vehicle,
            request.files.getlist("images"),
            request.form.getlist("image_url"),
        )
        db.session.commit()
        flash("Vehicle created.", "success")
        return redirect(url_for("admin_vehicles.index"))

    return render_template("admin/vehicles/form.html", vehicle=None)


@bp.route("/<int:vehicle_id>", methods=["GET", "POST"])
@login_required
def edit(vehicle_id):
    vehicle = Vehicle.query.get_or_404(vehicle_id)
    if request.method == "POST":
        if not validate_csrf():
            abort(400)
        form = _read_vehicle_form(vehicle)
        for key, value in form.items():
            setattr(vehicle, key, value)
        db.session.flush()
        _apply_images(
            vehicle,
            request.files.getlist("images"),
            request.form.getlist("image_url"),
        )
        db.session.commit()
        flash("Vehicle updated.", "success")
        return redirect(url_for("admin_vehicles.index"))

    return render_template("admin/vehicles/form.html", vehicle=vehicle)


@bp.post("/<int:vehicle_id>/delete")
@login_required
def delete(vehicle_id):
    if not validate_csrf():
        abort(400)
    vehicle = Vehicle.query.get_or_404(vehicle_id)
    db.session.delete(vehicle)
    db.session.commit()
    flash("Vehicle deleted.", "success")
    return redirect(url_for("admin_vehicles.index"))


@bp.post("/<int:vehicle_id>/images/<int:image_id>/delete")
@login_required
def delete_image(vehicle_id, image_id):
    if not validate_csrf():
        abort(400)
    image = VehicleImage.query.filter_by(
        id=image_id, vehicle_id=vehicle_id
    ).first_or_404()
    db.session.delete(image)
    db.session.commit()
    flash("Image removed.", "success")
    return redirect(url_for("admin_vehicles.edit", vehicle_id=vehicle_id))


@bp.post("/<int:vehicle_id>/images/<int:image_id>/primary")
@login_required
def set_primary(vehicle_id, image_id):
    if not validate_csrf():
        abort(400)
    vehicle = Vehicle.query.get_or_404(vehicle_id)
    for image in vehicle.images:
        image.is_primary = image.id == image_id
    db.session.commit()
    flash("Primary image updated.", "success")
    return redirect(url_for("admin_vehicles.edit", vehicle_id=vehicle_id))
