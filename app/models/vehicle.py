from datetime import datetime

from . import db

VEHICLE_STATUSES = ("available", "reserved", "sold", "draft")
BODY_TYPES = ("Hatchback", "Sedan", "SUV", "MUV / MPV", "Coupe", "Convertible", "Pickup")
FUEL_TYPES = ("Petrol", "Diesel", "CNG", "Electric", "Hybrid")
TRANSMISSION_TYPES = ("Manual", "Automatic", "AMT", "CVT", "DCT")
DRIVE_TYPES = ("FWD", "RWD", "AWD", "4WD")
ENGINE_TYPES = (
    "Inline-3",
    "Inline-4",
    "Inline-6",
    "V6",
    "V8",
    "Flat-6",
    "Electric Motor",
    "Other",
)
CONDITIONS = ("Excellent", "Very Good", "Good", "Fair")

FEATURE_OPTIONS = (
    "Air Conditioning",
    "Automatic Climate Control",
    "Sunroof",
    "Panoramic Roof",
    "Cruise Control",
    "Parking Sensors",
    "Reverse Camera",
    "360 Camera",
    "ABS",
    "Airbags",
    "ESP",
    "Infotainment",
    "Apple CarPlay",
    "Android Auto",
    "Power Windows",
    "Power Seats",
    "Power Steering",
    "Alloy Wheels",
    "LED Lights",
    "Push-button Start",
    "Keyless Entry",
    "Central Locking",
    "Rear AC Vents",
    "Heated Seats",
    "Leather Upholstery",
    "Fog Lamps",
    "Roof Rails",
    "Touchscreen",
    "Bluetooth",
    "Navigation",
    "Traction Control",
    "Hill Assist",
)


class Vehicle(db.Model):
    __tablename__ = "vehicles"

    id = db.Column(db.Integer, primary_key=True)
    stock_id = db.Column(db.String(40), unique=True, nullable=False, index=True)

    brand = db.Column(db.String(60), nullable=False)
    model = db.Column(db.String(80), nullable=False)
    variant = db.Column(db.String(80), nullable=True)
    year = db.Column(db.Integer, nullable=False)
    registration_year = db.Column(db.Integer, nullable=True)
    registration_location = db.Column(db.String(120), nullable=True)
    body_type = db.Column(db.String(40), nullable=False, default="Sedan")
    status = db.Column(db.String(20), nullable=False, default="available", index=True)
    featured = db.Column(db.Boolean, nullable=False, default=False)

    selling_price = db.Column(db.Numeric(14, 2), nullable=False, default=0)
    list_price = db.Column(db.Numeric(14, 2), nullable=True)
    price_fixed = db.Column(db.Boolean, nullable=False, default=True)
    financing_note = db.Column(db.Text, nullable=True)

    km_driven = db.Column(db.Integer, nullable=True, default=0)
    owners = db.Column(db.Integer, nullable=True, default=1)
    condition = db.Column(db.String(30), nullable=True)

    fuel_type = db.Column(db.String(20), nullable=True, index=True)
    engine_type = db.Column(db.String(30), nullable=True)
    displacement = db.Column(db.Float, nullable=True)
    power = db.Column(db.String(40), nullable=True)
    torque = db.Column(db.String(40), nullable=True)

    transmission = db.Column(db.String(20), nullable=True, index=True)
    drive_type = db.Column(db.String(10), nullable=True)

    exterior_color = db.Column(db.String(40), nullable=True)
    interior_color = db.Column(db.String(40), nullable=True)
    seating_capacity = db.Column(db.Integer, nullable=True)
    doors = db.Column(db.Integer, nullable=True)

    features = db.Column(db.JSON, nullable=True, default=list)
    description = db.Column(db.Text, nullable=True)

    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    images = db.relationship(
        "VehicleImage",
        backref="vehicle",
        cascade="all, delete-orphan",
        order_by="VehicleImage.position",
        lazy="selectin",
    )

    def __repr__(self):
        return f"<Vehicle {self.id} {self.brand} {self.model}>"

    @property
    def display_title(self):
        parts = [self.brand, self.model]
        if self.variant:
            parts.append(self.variant)
        return " ".join(parts)

    @property
    def price_label(self):
        value = float(self.selling_price or 0)
        if value >= 10000000:
            return f"₹{value / 10000000:.2f} Cr"
        if value >= 100000:
            return f"₹{value / 100000:.2f} L"
        return f"₹{value:,.0f}"

    @property
    def full_price_label(self):
        value = float(self.selling_price or 0)
        return f"₹{value:,.0f}"

    @property
    def list_price_label(self):
        if not self.list_price:
            return ""
        return f"₹{float(self.list_price):,.0f}"

    @property
    def primary_image(self):
        image = None
        for item in self.images:
            if item.is_primary:
                image = item
                break
        if image is None:
            image = self.images[0] if self.images else None
        return image.filename if image else None

    @property
    def feature_list(self):
        if not self.features:
            return []
        return self.features

    @property
    def km_label(self):
        if self.km_driven is None:
            return ""
        return f"{self.km_driven:,} km"

    @property
    def owner_label(self):
        if self.owners is None:
            return ""
        if self.owners == 1:
            return "1 Owner"
        return f"{self.owners} Owners"


class VehicleImage(db.Model):
    __tablename__ = "vehicle_images"

    id = db.Column(db.Integer, primary_key=True)
    vehicle_id = db.Column(
        db.Integer, db.ForeignKey("vehicles.id"), nullable=False
    )
    filename = db.Column(db.String(300), nullable=False)
    alt = db.Column(db.String(200), nullable=True)
    is_primary = db.Column(db.Boolean, nullable=False, default=False)
    position = db.Column(db.Integer, nullable=False, default=0)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    def __repr__(self):
        return f"<VehicleImage {self.id} {self.filename}>"
