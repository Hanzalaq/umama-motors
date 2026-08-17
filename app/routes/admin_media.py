from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from ..models import Media, db
from ..services.auth import login_required
from ..services.images import save_image, save_video
from ..services.security import validate_csrf

bp = Blueprint("admin_media", __name__, url_prefix="/admin/media")


@bp.route("/")
@login_required
def index():
    gallery = (
        Media.query.filter_by(category="showroom_gallery")
        .order_by(Media.position.asc())
        .all()
    )
    video = (
        Media.query.filter_by(category="showroom_video")
        .order_by(Media.position.asc())
        .first()
    )
    return render_template("admin/media/index.html", gallery=gallery, video=video)


@bp.post("/gallery/upload")
@login_required
def upload_gallery():
    if not validate_csrf():
        abort(400)
    files = request.files.getlist("images")
    added = 0
    for file in files:
        filename = save_image(file)
        if not filename:
            continue
        db.session.add(
            Media(
                kind="image",
                category="showroom_gallery",
                filename=filename,
                is_active=True,
                position=Media.query.filter_by(
                    category="showroom_gallery"
                ).count()
                + added,
            )
        )
        added += 1
    db.session.commit()
    flash(f"{added} image(s) added to the gallery.", "success")
    return redirect(url_for("admin_media.index"))


@bp.post("/video/upload")
@login_required
def upload_video():
    if not validate_csrf():
        abort(400)
    file = request.files.get("video")
    filename = save_video(file) if file and file.filename else None
    embed = request.form.get("embed_url", "").strip()
    title = request.form.get("title", "").strip()

    if not filename and not embed:
        flash("Upload a video file or provide an embed URL.", "error")
        return redirect(url_for("admin_media.index"))

    for existing in Media.query.filter_by(category="showroom_video").all():
        existing.is_active = False

    db.session.add(
        Media(
            kind="video",
            category="showroom_video",
            filename=filename or embed,
            title=title or "Showroom Video",
            is_active=True,
            position=0,
        )
    )
    db.session.commit()
    flash("Showroom video updated.", "success")
    return redirect(url_for("admin_media.index"))


@bp.post("/<int:media_id>/toggle")
@login_required
def toggle(media_id):
    if not validate_csrf():
        abort(400)
    media = Media.query.get_or_404(media_id)
    if media.category == "showroom_video":
        if not media.is_active:
            for existing in Media.query.filter_by(category="showroom_video").all():
                existing.is_active = False
            media.is_active = True
    else:
        media.is_active = not media.is_active
    db.session.commit()
    flash("Media updated.", "success")
    return redirect(url_for("admin_media.index"))


@bp.post("/<int:media_id>/delete")
@login_required
def delete(media_id):
    if not validate_csrf():
        abort(400)
    media = Media.query.get_or_404(media_id)
    db.session.delete(media)
    db.session.commit()
    flash("Media deleted.", "success")
    return redirect(url_for("admin_media.index"))


@bp.post("/<int:media_id>/position")
@login_required
def position(media_id):
    if not validate_csrf():
        abort(400)
    media = Media.query.get_or_404(media_id)
    try:
        media.position = int(request.form.get("position", media.position))
    except ValueError:
        pass
    db.session.commit()
    return redirect(url_for("admin_media.index"))
