
import re
from functools import wraps

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    session
)

from app.extensions import db
from app.models import User, FamilyProfile


family_bp = Blueprint("family", __name__)


def family_login_required(view):

    @wraps(view)
    def wrapped_view(*args, **kwargs):

        user_id = session.get("user_id")

        if not user_id:
            flash("Please log in to continue.", "error")
            return redirect(url_for("auth.login"))

        user = db.session.get(User, user_id)

        if not user or user.account_status != "active":
            session.clear()
            flash("Please log in again.", "error")
            return redirect(url_for("auth.login"))

        return view(*args, **kwargs)

    return wrapped_view


@family_bp.route("/family-profile", methods=["GET", "POST"])
@family_login_required
def profile():

    user_id = session["user_id"]

    profile = FamilyProfile.query.filter_by(
        user_id=user_id
    ).first()

    if request.method == "POST":

        family_name = request.form.get(
            "family_name", ""
        ).strip()

        contact_number = request.form.get(
            "contact_number", ""
        ).strip()

        address = request.form.get(
            "address", ""
        ).strip()

        city = request.form.get(
            "city", ""
        ).strip()

        district = request.form.get(
            "district", ""
        ).strip()

        state = request.form.get(
            "state", ""
        ).strip()

        pin_code = request.form.get(
            "pin_code", ""
        ).strip()

        about_family = request.form.get(
            "about_family", ""
        ).strip()

        # Validation

        if not family_name or len(family_name) > 150:
            flash("Please enter a valid family name.", "error")
            return render_template("family_profile.html", profile=profile)

        if contact_number and not re.fullmatch(
            r"[6-9][0-9]{9}", contact_number
        ):
            flash("Please enter a valid 10-digit contact number.", "error")
            return render_template("family_profile.html", profile=profile)

        if pin_code and not re.fullmatch(
            r"[0-9]{6}", pin_code
        ):
            flash("Please enter a valid 6-digit PIN code.", "error")
            return render_template("family_profile.html", profile=profile)

        if any(len(value) > limit for value, limit in [
            (address, 300),
            (city, 100),
            (district, 100),
            (state, 100),
            (about_family, 5000)
        ]):
            flash("One or more fields are too long.", "error")
            return render_template("family_profile.html", profile=profile)

        if not profile:
            profile = FamilyProfile(user_id=user_id)

        profile.family_name = family_name
        profile.contact_number = (
            "+91" + contact_number if contact_number else None
        )
        profile.address = address or None
        profile.city = city or None
        profile.district = district or None
        profile.state = state or None
        profile.pin_code = pin_code or None
        profile.about_family = about_family or None

        try:
            db.session.add(profile)
            db.session.commit()

            flash("Family profile saved successfully!", "success")

            return redirect(url_for("family.profile"))

        except Exception:
            db.session.rollback()
            flash("Unable to save profile. Please try again.", "error")

    return render_template(
        "family_profile.html",
        profile=profile
    )
