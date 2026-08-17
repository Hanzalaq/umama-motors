import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-change-me")

    instance_path = Path(__file__).resolve().parent.parent / "instance"
    instance_path.mkdir(parents=True, exist_ok=True)

    db_url = os.environ.get("DATABASE_URL")
    if not db_url:
        db_url = f"sqlite:///{instance_path / 'umama.db'}"
    SQLALCHEMY_DATABASE_URI = db_url
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    MAX_CONTENT_LENGTH = int(os.environ.get("MAX_CONTENT_LENGTH", 8 * 1024 * 1024))
    UPLOAD_FOLDER = Path(__file__).resolve().parent / "static" / "uploads"
    UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
    ALLOWED_IMAGE_EXTENSIONS = {"jpg", "jpeg", "png", "webp", "gif"}
    ALLOWED_VIDEO_EXTENSIONS = {"mp4", "webm", "ogv", "mov"}

    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
