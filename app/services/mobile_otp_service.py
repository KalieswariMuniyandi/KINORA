
from datetime import datetime, timedelta, timezone
import secrets

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from app.extensions import db
from app.models.otp import MobileOTP


OTP_EXPIRY_MINUTES = 5
OTP_RESEND_COOLDOWN_SECONDS = 60


def generate_otp():
    return f"{secrets.randbelow(1_000_000):06d}"


def create_mobile_otp(user_id):
    now = datetime.now(timezone.utc)

    latest_otp = (
        MobileOTP.query
        .filter_by(user_id=user_id)
        .order_by(MobileOTP.created_at.desc())
        .first()
    )

    if latest_otp:
        created_at = latest_otp.created_at

        if created_at.tzinfo is None:
            created_at = created_at.replace(tzinfo=timezone.utc)

        elapsed = (now - created_at).total_seconds()

        if elapsed < OTP_RESEND_COOLDOWN_SECONDS:
            return None

    # Invalidate previous unused OTPs
    MobileOTP.query.filter_by(
        user_id=user_id,
        is_used=False
    ).update(
        {"is_used": True},
        synchronize_session=False
    )

    otp = generate_otp()

    otp_record = MobileOTP(
        user_id=user_id,
        otp_hash=generate_password_hash(otp),
        expires_at=now + timedelta(minutes=OTP_EXPIRY_MINUTES),
        is_used=False,
        created_at=now
    )

    try:
        db.session.add(otp_record)
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

    return otp


def verify_mobile_otp(user_id, submitted_otp):

    if (
        not isinstance(submitted_otp, str)
        or len(submitted_otp) != 6
        or not submitted_otp.isascii()
        or not submitted_otp.isdigit()
    ):
        return False

    otp_record = (
        MobileOTP.query
        .filter_by(
            user_id=user_id,
            is_used=False
        )
        .order_by(MobileOTP.created_at.desc())
        .first()
    )

    if not otp_record or otp_record.is_expired():
        return False

    if not check_password_hash(
        otp_record.otp_hash,
        submitted_otp
    ):
        return False

    otp_record.is_used = True

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

    return True
