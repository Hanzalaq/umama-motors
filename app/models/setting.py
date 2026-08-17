from . import db

SETTING_GROUPS = ("business", "showroom")


class Setting(db.Model):
    """Generic key/value setting grouped into business or showroom."""

    __tablename__ = "settings"

    id = db.Column(db.Integer, primary_key=True)
    group = db.Column(db.String(30), nullable=False, default="business", index=True)
    key = db.Column(db.String(100), nullable=False)
    value = db.Column(db.Text, nullable=True)

    __table_args__ = (db.UniqueConstraint("group", "key", name="uq_setting_group_key"),)

    def __repr__(self):
        return f"<Setting {self.group}.{self.key}>"
