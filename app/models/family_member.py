
from datetime import datetime, timezone

from app.extensions import db


class FamilyMember(db.Model):
    __tablename__ = "family_members"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    family_profile_id = db.Column(
        db.Integer,
        db.ForeignKey("family_profiles.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    full_name = db.Column(
        db.String(100),
        nullable=False
    )

    relationship = db.Column(
        db.String(50),
        nullable=False
    )

    date_of_birth = db.Column(
        db.Date,
        nullable=True
    )

    contact_number = db.Column(
        db.String(15),
        nullable=True
    )

    education = db.Column(
        db.String(150),
        nullable=True
    )

    occupation = db.Column(
        db.String(150),
        nullable=True
    )

    about = db.Column(
        db.Text,
        nullable=True
    )

    profile_photo = db.Column(
        db.String(255),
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
        return f"<FamilyMember {self.full_name}>"
