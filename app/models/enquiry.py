from datetime import datetime

from . import db

INQUIRY_STATUSES = ("Open", "Converted", "Closed")


class Enquiry(db.Model):
    __tablename__ = "enquiries"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(30), nullable=True)
    email = db.Column(db.String(160), nullable=True)
    message = db.Column(db.Text, nullable=True)
    vehicle_id = db.Column(
        db.Integer, db.ForeignKey("vehicles.id"), nullable=True
    )
    status = db.Column(db.String(20), nullable=False, default="Open")
    lead_id = db.Column(db.Integer, db.ForeignKey("leads.id"), nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    lead = db.relationship("Lead", backref="enquiries", lazy="selectin")
    vehicle = db.relationship("Vehicle", lazy="selectin")

    def __repr__(self):
        return f"<Enquiry {self.id} {self.name}>"
