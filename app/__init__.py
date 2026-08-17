from datetime import date, datetime

from flask import Flask, abort, render_template, request, url_for
from markupsafe import Markup

from .config import Config
from .models import (
    BODY_TYPES,
    CONDITIONS,
    DRIVE_TYPES,
    ENGINE_TYPES,
    FEATURE_OPTIONS,
    FUEL_TYPES,
    LEAD_SOURCES,
    LEAD_STATUSES,
    SETTING_GROUPS,
    TRANSMISSION_TYPES,
    VEHICLE_STATUSES,
    db,
)
from .services.security import generate_csrf_token, validate_csrf
from .services.settings import get_group_settings


def create_app(config_class=Config):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config_class)
    app.config.from_pyfile("config.py", silent=True)

    db.init_app(app)

    register_blueprints(app)
    register_template_helpers(app)
    register_error_handlers(app)
    register_guards(app)

    from .services.seed import register_cli

    register_cli(app)

    return app


def register_blueprints(app):
    from .routes import blueprints

    for blueprint in blueprints:
        app.register_blueprint(blueprint)


def register_guards(app):
    @app.before_request
    def csrf_protect():
        if request.method not in ("POST", "PUT", "PATCH", "DELETE"):
            return None
        if request.path.startswith("/admin/login"):
            return None
        if not validate_csrf():
            abort(400, description="Invalid or missing CSRF token.")
        return None


def register_template_helpers(app):
    @app.context_processor
    def inject_context():
        settings = get_group_settings("business")
        showroom = get_group_settings("showroom")
        return {
            "settings": settings,
            "showroom": showroom,
            "today": date.today(),
            "vehicle_statuses": VEHICLE_STATUSES,
            "body_types": BODY_TYPES,
            "fuel_types": FUEL_TYPES,
            "transmission_types": TRANSMISSION_TYPES,
            "drive_types": DRIVE_TYPES,
            "engine_types": ENGINE_TYPES,
            "conditions": CONDITIONS,
            "feature_options": FEATURE_OPTIONS,
            "lead_statuses": LEAD_STATUSES,
            "lead_sources": LEAD_SOURCES,
            "setting_groups": SETTING_GROUPS,
        }

    @app.template_global("csrf_token")
    def csrf_token():
        return generate_csrf_token()

    @app.template_global("csrf_field")
    def csrf_field():
        return Markup(
            f'<input type="hidden" name="csrf_token" value="{csrf_token()}">'
        )

    @app.template_global("image_url")
    def image_url(filename):
        if not filename:
            return url_for("static", filename="img/placeholder.svg")
        if filename.startswith(("http://", "https://")):
            return filename
        return url_for("static", filename=filename)

    @app.template_filter("inr")
    def inr_filter(value):
        if value is None:
            return ""
        try:
            return f"₹{format(int(value), ',')}"
        except (TypeError, ValueError):
            return str(value)

    @app.template_filter("dt")
    def dt_filter(value, fmt="%d %b %Y"):
        if not value:
            return ""
        if isinstance(value, str):
            try:
                value = datetime.fromisoformat(value)
            except ValueError:
                return value
        return value.strftime(fmt)

    @app.template_filter("timeago")
    def timeago_filter(value):
        if not value:
            return ""
        if isinstance(value, str):
            try:
                value = datetime.fromisoformat(value)
            except ValueError:
                return value
        delta = datetime.utcnow() - value
        days = delta.days
        if days <= 0:
            hours = int(delta.seconds // 3600)
            if hours <= 0:
                minutes = int(delta.seconds // 60)
                return f"{minutes}m ago" if minutes else "just now"
            return f"{hours}h ago"
        if days < 7:
            return f"{days}d ago"
        if days < 30:
            return f"{days // 7}w ago"
        if days < 365:
            return f"{days // 30}mo ago"
        return f"{days // 365}y ago"


def register_error_handlers(app):
    @app.errorhandler(404)
    def not_found(error):
        return render_template("errors/404.html"), 404

    @app.errorhandler(400)
    def bad_request(error):
        return render_template("errors/400.html", error=error), 400

    @app.errorhandler(413)
    def too_large(error):
        return render_template("errors/413.html"), 413
