
from datetime import datetime, timezone

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from app.extensions import db


class User(db.Model):

    __tablename__ = "users"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    full_name = db.Column(
        db.String(100),
        nullable=False
    )

    # Email is optional
    email = db.Column(
        db.String(255),
        unique=True,
        nullable=True,
        index=True
    )

    # Mobile number is the primary login identifier
    phone_number = db.Column(
        db.String(15),
        unique=True,
        nullable=True,
        index=True
    )

    is_phone_verified = db.Column(
        db.Boolean,
        nullable=False,
        default=False
    )

    password_hash = db.Column(
        db.String(255),
        nullable=False
    )

    role = db.Column(
        db.String(20),
        nullable=False,
        default="user"
    )

    # Kept for compatibility with older accounts
    is_email_verified = db.Column(
        db.Boolean,
        nullable=False,
        default=False
    )

    account_status = db.Column(
        db.String(20),
        nullable=False,
        default="pending"
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(
            self.password_hash,
            password
        )

    def __repr__(self):
        return f"<User {self.phone_number}>"
