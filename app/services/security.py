import secrets

from flask import request, session


def generate_csrf_token():
    if "_csrf_token" not in session:
        session["_csrf_token"] = secrets.token_hex(16)
    return session["_csrf_token"]


def validate_csrf(token=None):
    expected = session.get("_csrf_token")
    if not expected:
        return False
    provided = token
    if provided is None:
        provided = request.form.get("csrf_token")
    if not provided:
        return False
    return secrets.compare_digest(expected, provided)
