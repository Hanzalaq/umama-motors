from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

from .vehicle import (  # noqa: E402
    BODY_TYPES,
    CONDITIONS,
    DRIVE_TYPES,
    ENGINE_TYPES,
    FEATURE_OPTIONS,
    FUEL_TYPES,
    TRANSMISSION_TYPES,
    VEHICLE_STATUSES,
    Vehicle,
    VehicleImage,
)
from .lead import LEAD_SOURCES, LEAD_STATUSES, Lead  # noqa: E402
from .enquiry import INQUIRY_STATUSES, Enquiry  # noqa: E402
from .admin import AdminUser  # noqa: E402
from .setting import SETTING_GROUPS, Setting  # noqa: E402
from .media import MEDIA_CATEGORIES, MEDIA_KINDS, Media  # noqa: E402

__all__ = [
    "db",
    "Vehicle",
    "VehicleImage",
    "Lead",
    "Enquiry",
    "AdminUser",
    "Setting",
    "Media",
    "VEHICLE_STATUSES",
    "BODY_TYPES",
    "FUEL_TYPES",
    "TRANSMISSION_TYPES",
    "DRIVE_TYPES",
    "ENGINE_TYPES",
    "CONDITIONS",
    "FEATURE_OPTIONS",
    "LEAD_STATUSES",
    "LEAD_SOURCES",
    "INQUIRY_STATUSES",
    "SETTING_GROUPS",
    "MEDIA_KINDS",
    "MEDIA_CATEGORIES",
]
