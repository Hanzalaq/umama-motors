from flask import session, redirect, url_for
from functools import wraps


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "admin_user_id" not in session:
            return redirect(url_for("admin_auth.login"))
        return view(*args, **kwargs)

    return wrapped
