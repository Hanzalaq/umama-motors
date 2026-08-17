from ..models import Setting, db


def get_setting(group, key, default=None):
    row = Setting.query.filter_by(group=group, key=key).first()
    if row is None:
        return default
    if row.value is None or row.value == "":
        return default
    return row.value


def get_group_settings(group):
    rows = Setting.query.filter_by(group=group).all()
    return {row.key: row.value for row in rows}


def set_settings(group, mapping):
    for key, value in mapping.items():
        if value is None:
            continue
        row = Setting.query.filter_by(group=group, key=key).first()
        if row is None:
            row = Setting(group=group, key=key, value=str(value))
            db.session.add(row)
        else:
            row.value = str(value)
    db.session.commit()
