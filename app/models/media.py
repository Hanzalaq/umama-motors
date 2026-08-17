from datetime import datetime

from . import db

MEDIA_KINDS = ("image", "video")
MEDIA_CATEGORIES = ("showroom_gallery", "showroom_video")


class Media(db.Model):
    """Reusable media: showroom gallery images and showroom videos.

    A video is either an uploaded file (filename set) or an external
    embed URL (YouTube, Vimeo or a generic embed iframe src).
    """

    __tablename__ = "media"

    id = db.Column(db.Integer, primary_key=True)
    kind = db.Column(db.String(10), nullable=False, default="image")
    category = db.Column(db.String(30), nullable=False, default="showroom_gallery")
    filename = db.Column(db.String(300), nullable=True)
    url = db.Column(db.String(500), nullable=True)
    title = db.Column(db.String(200), nullable=True)
    is_active = db.Column(db.Boolean, nullable=False, default=False)
    position = db.Column(db.Integer, nullable=False, default=0)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    def __repr__(self):
        return f"<Media {self.id} {self.kind}:{self.category}>"
