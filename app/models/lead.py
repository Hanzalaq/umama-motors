from datetime import datetime

from . import db

LEAD_STATUSES = (
    "New",
    "Contacted",
    "Follow-up",
    "Qualified",
    "Visit Scheduled",
    "Negotiation",
    "Converted",
    "Lost",
)
LEAD_SOURCES = ("Website", "Enquiry", "Call", "Walk-in", "Referral", "WhatsApp")


class Lead(db.Model):
    __tablename__ = "leads"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(30), nullable=True)
    email = db.Column(db.String(160), nullable=True)
    source = db.Column(db.String(40), nullable=True, default="Website")
    interested_vehicle_id = db.Column(
        db.Integer, db.ForeignKey("vehicles.id"), nullable=True
    )
    requirement = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(30), nullable=False, default="New", index=True)
    notes = db.Column(db.Text, nullable=True)
    follow_up_date = db.Column(db.Date, nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    interested_vehicle = db.relationship("Vehicle", lazy="selectin")

    def __repr__(self):
        return f"<Lead {self.id} {self.name}>"
