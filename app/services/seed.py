import json
import os
import shutil
from datetime import date, datetime, timedelta
from pathlib import Path

import click

from ..models import (
    AdminUser,
    Enquiry,
    Lead,
    Media,
    Setting,
    Vehicle,
    VehicleImage,
    db,
)

BASE_DIR = Path(__file__).resolve().parent.parent.parent
UPLOAD_FOLDER = Path(__file__).resolve().parent.parent / "static" / "uploads"

WIKI = {
    "bmw_m3": "https://upload.wikimedia.org/wikipedia/commons/thumb/8/8a/BMW_M3_Competition_%28G80%29_IMG_4041.jpg/330px-BMW_M3_Competition_%28G80%29_IMG_4041.jpg",
    "audi_a3": "https://upload.wikimedia.org/wikipedia/commons/thumb/1/1d/Audi_A3_8Y_Sedan_IMG_5936.jpg/330px-Audi_A3_8Y_Sedan_IMG_5936.jpg",
    "morris_mini": "https://upload.wikimedia.org/wikipedia/commons/thumb/2/2f/Morris_Mini-Minor_1959_%28621_AOK%29.jpg/330px-Morris_Mini-Minor_1959_%28621_AOK%29.jpg",
    "porsche_911": "https://upload.wikimedia.org/wikipedia/commons/thumb/a/a2/Porsche_911_No_1000000%2C_70_Years_Porsche_Sports_Car%2C_Berlin_%281X7A3888%29.jpg/330px-Porsche_911_No_1000000%2C_70_Years_Porsche_Sports_Car%2C_Berlin_%281X7A3888%29.jpg",
    "supra": "https://upload.wikimedia.org/wikipedia/commons/thumb/e/e5/2020_Toyota_GR_Supra_%28United_States%29.png/330px-2020_Toyota_GR_Supra_%28United_States%29.png",
    "fortuner": "https://upload.wikimedia.org/wikipedia/commons/thumb/6/66/2015_Toyota_Fortuner_%28New_Zealand%29.jpg/330px-2015_Toyota_Fortuner_%28New_Zealand%29.jpg",
    "creta": "https://upload.wikimedia.org/wikipedia/commons/thumb/2/25/2022_Hyundai_Creta_1.6_Plus_%28Chile%29_front_view.jpg/330px-2022_Hyundai_Creta_1.6_Plus_%28Chile%29_front_view.jpg",
    "swift": "https://upload.wikimedia.org/wikipedia/commons/thumb/3/3d/Suzuki_Swift_%282024%29_hybrid_DSC_6076.jpg/330px-Suzuki_Swift_%282024%29_hybrid_DSC_6076.jpg",
}

COMMON_FEATURES = [
    "Air Conditioning",
    "ABS",
    "Airbags",
    "Power Steering",
    "Power Windows",
    "Central Locking",
    "Bluetooth",
    "LED Lights",
]

VEHICLES = [
    {
        "stock_id": "UM-001",
        "brand": "BMW", "model": "3 Series", "variant": "M340i",
        "year": 2023, "registration_year": 2023,
        "registration_location": "Pune",
        "body_type": "Sedan", "status": "available", "featured": True,
        "selling_price": 5890000, "list_price": 6490000, "price_fixed": True,
        "financing_note": "Available on finance. EMI from ₹89,000/month.",
        "km_driven": 12400, "owners": 1, "condition": "Excellent",
        "fuel_type": "Petrol", "engine_type": "Inline-6",
        "displacement": 2993, "power": "503 bhp", "torque": "650 Nm",
        "transmission": "Automatic", "drive_type": "RWD",
        "exterior_color": "Frozen Dark Grey", "interior_color": "Fiona Red Merino",
        "seating_capacity": 5, "doors": 4,
        "features": COMMON_FEATURES + [
            "Automatic Climate Control", "Cruise Control", "Parking Sensors",
            "Reverse Camera", "Apple CarPlay", "Android Auto", "Power Seats",
            "Alloy Wheels", "Push-button Start", "Keyless Entry", "ESP",
            "Infotainment", "Touchscreen", "Navigation", "Sunroof",
        ],
        "description": (
            "A well-maintained BMW 3 Series M340i in pristine condition. "
            "Single owner, complete service history with BMW Pune and balance warranty "
            "until 2025. The car drives beautifully with the 3.0-litre inline-six and "
            "presents like new inside and out."
        ),
        "images": [WIKI["bmw_m3"]],
    },
    {
        "stock_id": "UM-002",
        "brand": "Audi", "model": "A3", "variant": "Technology 35 TFSI",
        "year": 2023, "registration_year": 2023,
        "registration_location": "Pune",
        "body_type": "Sedan", "status": "available", "featured": True,
        "selling_price": 3290000, "list_price": 3590000, "price_fixed": True,
        "financing_note": "Low-deposit finance plans available.",
        "km_driven": 9800, "owners": 1, "condition": "Excellent",
        "fuel_type": "Petrol", "engine_type": "Inline-4",
        "displacement": 1984, "power": "190 bhp", "torque": "320 Nm",
        "transmission": "DCT", "drive_type": "FWD",
        "exterior_color": "Navarra Blue", "interior_color": "Black",
        "seating_capacity": 5, "doors": 4,
        "features": COMMON_FEATURES + [
            "Automatic Climate Control", "Parking Sensors", "Reverse Camera",
            "Apple CarPlay", "Android Auto", "Alloy Wheels", "LED Lights",
            "Push-button Start", "Keyless Entry", "ESP", "Infotainment",
            "Cruise Control", "Sunroof", "Rear AC Vents",
        ],
        "description": (
            "Immaculate Audi A3 in the popular Technology trim. Under 10,000 km with "
            "a single owner and full Audi documentation. The perfect blend of "
            "refinement, efficiency and everyday usability."
        ),
        "images": [WIKI["audi_a3"]],
    },
    {
        "stock_id": "UM-003",
        "brand": "Morris", "model": "Mini-Minor", "variant": "Classic",
        "year": 1959, "registration_year": 1959,
        "registration_location": "Pune",
        "body_type": "Hatchback", "status": "available", "featured": True,
        "selling_price": 1250000, "list_price": 1600000, "price_fixed": False,
        "financing_note": None,
        "km_driven": 85000, "owners": 3, "condition": "Very Good",
        "fuel_type": "Petrol", "engine_type": "Inline-4",
        "displacement": 848, "power": "34 bhp", "torque": "60 Nm",
        "transmission": "Manual", "drive_type": "FWD",
        "exterior_color": "British Racing Green", "interior_color": "Green",
        "seating_capacity": 4, "doors": 2,
        "features": [],
        "description": (
            "A beautifully preserved 1959 Morris Mini-Minor, a genuine piece of "
            "automotive history. Recently recommissioned with sympathetic mechanical "
            "work while retaining its original character. A rare collector piece "
            "for classic car enthusiasts."
        ),
        "images": [WIKI["morris_mini"]],
    },
    {
        "stock_id": "UM-004",
        "brand": "Porsche", "model": "911", "variant": "Carrera",
        "year": 2023, "registration_year": 2023,
        "registration_location": "Pune",
        "body_type": "Coupe", "status": "sold", "featured": False,
        "selling_price": 19500000, "list_price": 20500000, "price_fixed": False,
        "financing_note": None,
        "km_driven": 5200, "owners": 1, "condition": "Excellent",
        "fuel_type": "Petrol", "engine_type": "Flat-6",
        "displacement": 2981, "power": "443 bhp", "torque": "530 Nm",
        "transmission": "Automatic", "drive_type": "RWD",
        "exterior_color": "GT Silver", "interior_color": "Black leather",
        "seating_capacity": 4, "doors": 2,
        "features": COMMON_FEATURES + [
            "Cruise Control", "Parking Sensors", "Apple CarPlay",
            "Push-button Start", "Keyless Entry", "ESP", "Infotainment",
            "Power Seats", "Sport Chrono",
        ],
        "description": (
            "A stunning 911 Carrera, now sold. This example shows how quickly "
            "exceptional cars leave our showroom. Register your interest with us and "
            "we will source your ideal 911."
        ),
        "images": [WIKI["porsche_911"]],
    },
    {
        "stock_id": "UM-005",
        "brand": "Toyota", "model": "GR Supra", "variant": "3.0 Premium",
        "year": 2020, "registration_year": 2020,
        "registration_location": "Mumbai",
        "body_type": "Coupe", "status": "available", "featured": False,
        "selling_price": 7800000, "list_price": 8200000, "price_fixed": True,
        "financing_note": "Finance and exchange offers available.",
        "km_driven": 21000, "owners": 2, "condition": "Very Good",
        "fuel_type": "Petrol", "engine_type": "Inline-6",
        "displacement": 2998, "power": "382 bhp", "torque": "500 Nm",
        "transmission": "Automatic", "drive_type": "RWD",
        "exterior_color": "Phantom Grey", "interior_color": "Red leather",
        "seating_capacity": 2, "doors": 2,
        "features": COMMON_FEATURES + [
            "Automatic Climate Control", "Cruise Control", "Parking Sensors",
            "Reverse Camera", "Apple CarPlay", "Power Seats", "Alloy Wheels",
            "Push-button Start", "Keyless Entry", "ESP", "Infotainment",
            "Sport Mode",
        ],
        "description": (
            "Toyota GR Supra 3.0 Premium in excellent mechanical condition. "
            "Two owners with a full service record. A genuine driver's car with "
            "sculpted styling and outstanding performance."
        ),
        "images": [WIKI["supra"]],
    },
    {
        "stock_id": "UM-006",
        "brand": "Toyota", "model": "Fortuner", "variant": "4x4 AT",
        "year": 2022, "registration_year": 2022,
        "registration_location": "Pune",
        "body_type": "SUV", "status": "available", "featured": True,
        "selling_price": 3850000, "list_price": 4150000, "price_fixed": True,
        "financing_note": "Attractive used-car finance from leading banks.",
        "km_driven": 31000, "owners": 1, "condition": "Excellent",
        "fuel_type": "Diesel", "engine_type": "Inline-4",
        "displacement": 2755, "power": "201 bhp", "torque": "500 Nm",
        "transmission": "Automatic", "drive_type": "4WD",
        "exterior_color": "White Pearl", "interior_color": "Beige",
        "seating_capacity": 7, "doors": 5,
        "features": COMMON_FEATURES + [
            "Automatic Climate Control", "Cruise Control", "Parking Sensors",
            "Reverse Camera", "Alloy Wheels", "Push-button Start",
            "Keyless Entry", "ESP", "Infotainment", "Touchscreen",
            "Fog Lamps", "Roof Rails", "Hill Assist", "Traction Control",
            "Rear AC Vents",
        ],
        "description": (
            "Legendary Toyota Fortuner 4x4 Automatic in factory White Pearl. "
            "Single owner, Toyota service history and a powerful 2.8-litre diesel. "
            "Rugged, reliable and supremely comfortable for long journeys."
        ),
        "images": [WIKI["fortuner"]],
    },
    {
        "stock_id": "UM-007",
        "brand": "Hyundai", "model": "Creta", "variant": "SX 1.5",
        "year": 2021, "registration_year": 2021,
        "registration_location": "Pune",
        "body_type": "SUV", "status": "available", "featured": False,
        "selling_price": 1549000, "list_price": 1620000, "price_fixed": True,
        "financing_note": "EMI from ₹23,000/month.",
        "km_driven": 18500, "owners": 1, "condition": "Excellent",
        "fuel_type": "Petrol", "engine_type": "Inline-4",
        "displacement": 1497, "power": "115 bhp", "torque": "144 Nm",
        "transmission": "CVT", "drive_type": "FWD",
        "exterior_color": "Titan Grey", "interior_color": "Black",
        "seating_capacity": 5, "doors": 5,
        "features": COMMON_FEATURES + [
            "Automatic Climate Control", "Reverse Camera", "Apple CarPlay",
            "Android Auto", "Alloy Wheels", "Push-button Start",
            "Keyless Entry", "ESP", "Infotainment", "Touchscreen",
            "Sunroof", "Rear AC Vents",
        ],
        "description": (
            "A well-kept Hyundai Creta SX with a smooth automatic transmission. "
            "Single owner and complete service history. The most sought-after "
            "compact SUV in India, ready for its next family."
        ),
        "images": [WIKI["creta"]],
    },
    {
        "stock_id": "UM-008",
        "brand": "Suzuki", "model": "Swift", "variant": "VXi",
        "year": 2024, "registration_year": 2024,
        "registration_location": "Pune",
        "body_type": "Hatchback", "status": "reserved", "featured": False,
        "selling_price": 745000, "list_price": 780000, "price_fixed": True,
        "financing_note": "Ideal first-car finance available.",
        "km_driven": 6400, "owners": 1, "condition": "Excellent",
        "fuel_type": "Petrol", "engine_type": "Inline-4",
        "displacement": 1197, "power": "90 bhp", "torque": "113 Nm",
        "transmission": "Manual", "drive_type": "FWD",
        "exterior_color": "Pearl Arctic White", "interior_color": "Black",
        "seating_capacity": 5, "doors": 5,
        "features": COMMON_FEATURES + [
            "Reverse Camera", "Apple CarPlay", "Android Auto",
            "Alloy Wheels", "Infotainment", "Touchscreen",
        ],
        "description": (
            "Nearly-new Suzuki Swift VXi, barely run in. Reserved for a customer "
            "in the coming days. If you are looking for a dependable, fuel-efficient "
            "hatchback, register your interest and we will notify you."
        ),
        "images": [WIKI["swift"]],
    },
]

LEADS = [
    {
        "name": "Aisha Rao", "phone": "+91 98765 43210",
        "email": "aisha.rao@gmail.com", "source": "Website",
        "vehicle_index": 0,
        "requirement": "Interested in the BMW M340i. Financing approved via HDFC, asked for a final walkaround.",
        "status": "Negotiation", "notes": "Compare with one other dealer. Send service history PDF.",
        "follow_up_days": 2,
    },
    {
        "name": "Rohan Mehta", "phone": "+91 98989 87676",
        "email": "rohan.mehta@corp.in", "source": "Enquiry",
        "vehicle_index": 1,
        "requirement": "Wants the Audi A3 Technology trim. Requested a weekend test drive.",
        "status": "Visit Scheduled", "notes": "Test drive booked for Saturday 11:00 AM.",
        "follow_up_days": 1,
    },
    {
        "name": "Priya Sharma", "phone": "+91 99887 76655",
        "email": "priya.sharma@gmail.com", "source": "Website",
        "vehicle_index": 3,
        "requirement": "Enquired about the Porsche 911 but the price was slightly above budget.",
        "status": "New", "notes": "",
        "follow_up_days": 4,
    },
    {
        "name": "Neha Patil", "phone": "+91 98220 11223",
        "email": "neha.patil@yahoo.in", "source": "Call",
        "vehicle_index": 7,
        "requirement": "Interested in the Swift VXi. Asked whether a later batch is expected.",
        "status": "Contacted", "notes": "Told her about the reservation; will follow up when available.",
        "follow_up_days": 3,
    },
]

ENQUIRIES = [
    {
        "name": "Deepa Iyer", "phone": "+91 99600 44556",
        "email": "deepa.iyer@gmail.com",
        "vehicle_index": 1,
        "message": "Looking for a petrol sedan under ₹35 lakh, preferably blue. Is the Audi A3 still available?",
        "status": "Open", "lead_index": None,
    },
    {
        "name": "Kunal Mehta", "phone": "+91 91670 88990",
        "email": "kunal.mehta@corp.in",
        "vehicle_index": 0,
        "message": "Is the BMW still available? Can I book a test drive this weekend?",
        "status": "Open", "lead_index": 0,
    },
    {
        "name": "Kavita Joshi", "phone": "+91 98810 22334",
        "email": None,
        "vehicle_index": None,
        "message": "Do you have any compact hatchbacks under ₹8 lakh available?",
        "status": "Open", "lead_index": None,
    },
]

SETTINGS = {
    ("business", "business_name"): "Umama Motors",
    ("business", "tagline"): "Your trusted partner in automotive solutions.",
    ("business", "logo"): "logo.svg",
    ("business", "about_text"): (
        "At Umama Motors, we redefine premium car ownership through meticulous "
        "curation and dedicated service. Founded in Pune with a passion for "
        "precision, we offer a carefully selected range of new and certified "
        "pre-owned vehicles that meet strict standards for performance, safety "
        "and appearance."
    ),
    ("business", "phone"): "+91 92706 01306",
    ("business", "whatsapp"): "919270601306",
    ("business", "email"): "hanzalaqureshi2510@gmail.com",
    ("business", "address"): "Quraish Nagar, Pune, Maharashtra 411011",
    ("business", "business_hours"): "Mon - Sat: 9:30 AM - 7:30 PM",
    ("business", "facebook"): "",
    ("business", "instagram"): "",
    ("business", "linkedin"): "",
    ("business", "twitter"): "",
    ("showroom", "showroom_address"): "Quraish Nagar, Pune, Maharashtra 411011",
    ("showroom", "maps_embed_url"): (
        "https://www.google.com/maps/embed?pb=!1m18!1m12!1m3!1d3783.720729387419!"
        "2d73.878212!3d18.508746!2m3!1f0!2f0!3f0!3m2!1i1024!2i768!4f13.1!3m3!1m2!"
        "1s0x3bc2c0481deb0a0d%3A0x5293989772ee325f!2sQuraish%20Nagar!5e0!3m2!1sen!2sin"
    ),
    ("showroom", "business_hours"): "Mon - Sat: 9:30 AM - 7:30 PM",
}


def _seed_settings():
    existing = {row.key for row in Setting.query.all()}
    for (group, key), value in SETTINGS.items():
        if key in existing:
            continue
        db.session.add(Setting(group=group, key=key, value=str(value)))


def _seed_admin():
    if AdminUser.query.first():
        return None
    email = os.environ.get("ADMIN_EMAIL", "admin@umamamotors.com")
    password = os.environ.get("ADMIN_PASSWORD", "umamaadmin123")
    name = os.environ.get("ADMIN_NAME", "Umama Admin")
    user = AdminUser(name=name, email=email)
    user.set_password(password)
    db.session.add(user)
    return {"email": email, "password": password}


def _seed_vehicles():
    for index, data in enumerate(VEHICLES):
        images = data.pop("images")
        vehicle = Vehicle(**data)
        db.session.add(vehicle)
        db.session.flush()
        VEHICLES[index]["id"] = vehicle.id
        for pos, filename in enumerate(images):
            db.session.add(
                VehicleImage(
                    vehicle_id=vehicle.id,
                    filename=filename,
                    is_primary=pos == 0,
                    position=pos,
                )
            )


def _seed_media():
    """Preserve the existing showroom video by copying it into managed media."""
    candidates = [
        BASE_DIR / "videos" / "Google AI _ Car Show.mp4",
        BASE_DIR / "app" / "static" / "videos" / "Google AI _ Car Show.mp4",
    ]
    source = next((p for p in candidates if p.exists()), None)
    target = UPLOAD_FOLDER / "showroom-video.mp4"
    if source and not target.exists():
        UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)

    if Media.query.filter_by(category="showroom_video").first():
        return
    if target.exists():
        db.session.add(
            Media(
                kind="video",
                category="showroom_video",
                filename="uploads/showroom-video.mp4",
                title="Showroom Walkthrough",
                is_active=True,
                position=0,
            )
        )
    elif source:
        # Fallback: reference the video through the static folder directly.
        db.session.add(
            Media(
                kind="video",
                category="showroom_video",
                filename="videos/Google AI _ Car Show.mp4",
                title="Showroom Walkthrough",
                is_active=True,
                position=0,
            )
        )


def _seed_leads():
    for index, data in enumerate(LEADS):
        data = dict(data)
        days = data.pop("follow_up_days")
        vehicle_index = data.pop("vehicle_index")
        follow_up_date = None
        if days is not None:
            follow_up_date = date.today() + timedelta(days=days)
        lead = Lead(
            interested_vehicle_id=VEHICLES[vehicle_index]["id"],
            follow_up_date=follow_up_date,
            created_at=datetime.utcnow() - timedelta(days=index),
            updated_at=datetime.utcnow() - timedelta(days=index),
            **data,
        )
        db.session.add(lead)
        db.session.flush()
        LEADS[index]["id"] = lead.id


def _seed_enquiries():
    for index, data in enumerate(ENQUIRIES):
        data = dict(data)
        vehicle_index = data.pop("vehicle_index")
        lead_index = data.pop("lead_index")
        vehicle_id = VEHICLES[vehicle_index]["id"] if vehicle_index is not None else None
        lead_id = LEADS[lead_index]["id"] if lead_index is not None else None
        db.session.add(
            Enquiry(
                vehicle_id=vehicle_id,
                lead_id=lead_id,
                created_at=datetime.utcnow() - timedelta(days=index * 2 + 1),
                **data,
            )
        )


def seed_database():
    """Populate the database with demo data. Idempotent: skips if data exists."""
    if Vehicle.query.first():
        print("Seed skipped: vehicles already exist.")
        return
    created_admin = _seed_admin()
    _seed_vehicles()
    _seed_leads()
    _seed_enquiries()
    _seed_settings()
    _seed_media()
    db.session.commit()
    print("Seed complete.")
    if created_admin:
        print(f"Admin account: {created_admin['email']} / {created_admin['password']}")


def register_cli(app):
    @app.cli.command("init-db")
    def init_db_command():
        """Create all database tables."""
        db.create_all()
        print("Database tables created.")

    @app.cli.command("seed")
    def seed_command():
        """Seed the database with demo data."""
        db.create_all()
        seed_database()

    @app.cli.command("reset-db")
    def reset_db_command():
        """Drop and recreate all tables, then seed demo data."""
        db.drop_all()
        db.create_all()
        seed_database()
        print("Database reset complete.")
