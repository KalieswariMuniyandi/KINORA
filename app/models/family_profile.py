
from datetime import datetime, timezone

from app.extensions import db


class FamilyProfile(db.Model):

    __tablename__ = "family_profiles"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    # Each account can have only one family profile
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True
    )

    family_name = db.Column(
        db.String(150),
        nullable=False
    )

    contact_number = db.Column(
        db.String(15),
        nullable=True
    )

    address = db.Column(
        db.String(300),
        nullable=True
    )

    city = db.Column(
        db.String(100),
        nullable=True
    )

    district = db.Column(
        db.String(100),
        nullable=True
    )

    state = db.Column(
        db.String(100),
        nullable=True
    )

    pin_code = db.Column(
        db.String(6),
        nullable=True
    )

    about_family = db.Column(
        db.Text,
        nullable=True
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )

    updated_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc)
    )

    def __repr__(self):
        return f"<FamilyProfile {self.family_name}>"
