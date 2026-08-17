from pathlib import Path

import uuid

from flask import current_app


def _allowed_extensions(kind):
    key = "ALLOWED_VIDEO_EXTENSIONS" if kind == "video" else "ALLOWED_IMAGE_EXTENSIONS"
    return current_app.config.get(key, set())


def allowed_file(filename, kind="image"):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in _allowed_extensions(kind)
    )


def save_upload(file_storage, kind="image"):
    """Save an uploaded image/video and return its relative static path.

    Returns None if the file is invalid.
    """
    if not file_storage or not file_storage.filename:
        return None
    if not allowed_file(file_storage.filename, kind):
        return None

    ext = file_storage.filename.rsplit(".", 1)[1].lower()
    name = f"{uuid.uuid4().hex}.{ext}"
    folder = Path(current_app.config["UPLOAD_FOLDER"])
    folder.mkdir(parents=True, exist_ok=True)
    file_storage.save(folder / name)
    return f"uploads/{name}"


def save_image(file_storage):
    return save_upload(file_storage, kind="image")


def save_video(file_storage):
    return save_upload(file_storage, kind="video")
