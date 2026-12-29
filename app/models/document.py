
from datetime import datetime, timezone

from app.extensions import db


class FamilyDocument(db.Model):
    __tablename__ = "family_documents"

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

    member_id = db.Column(
        db.Integer,
        db.ForeignKey("family_members.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    uploaded_by = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    document_name = db.Column(
        db.String(150),
        nullable=False
    )

    category = db.Column(
        db.String(100),
        nullable=False
    )

    original_filename = db.Column(
        db.String(255),
        nullable=False
    )

    stored_filename = db.Column(
        db.String(255),
        nullable=False,
        unique=True
    )

    file_type = db.Column(
        db.String(100),
        nullable=False
    )

    file_size = db.Column(
        db.Integer,
        nullable=False
    )

    # SHA-256 hash for duplicate file detection
    sha256_hash = db.Column(
        db.String(64),
        nullable=True,
        index=True
    )

    uploaded_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )

    def __repr__(self):
        return f"<FamilyDocument {self.document_name}>"
