
import re
from functools import wraps

from flask import (
    Blueprint,
    render_template,
    session,
    redirect,
    url_for,
    flash,
    g,
    request
)

from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models import User


main_bp = Blueprint("main", __name__)


def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        user_id = session.get("user_id")

        if not user_id:
            flash("Please log in to continue.", "error")
            return redirect(url_for("auth.login"))

        user = db.session.get(User, user_id)

        if not user or user.account_status != "active":
            session.clear()
            flash("Your session is invalid. Please log in again.", "error")
            return redirect(url_for("auth.login"))

        g.current_user = user
        return view(*args, **kwargs)

    return wrapped_view


def admin_required(view):
    @wraps(view)
    @login_required
    def wrapped_view(*args, **kwargs):
        if g.current_user.role != "master_admin":
            flash("You do not have permission to access this page.", "error")
            return redirect(url_for("main.dashboard"))

        return view(*args, **kwargs)

    return wrapped_view


@main_bp.route("/")
def home():
    if session.get("user_id"):
        user = db.session.get(User, session.get("user_id"))

        if user and user.account_status == "active":
            if user.role == "master_admin":
                return redirect(url_for("admin.dashboard"))

            return redirect(url_for("main.dashboard"))

        session.clear()

    return render_template("index.html")


@main_bp.route("/dashboard")
@login_required
def dashboard():
    if g.current_user.role == "master_admin":
        return redirect(url_for("admin.dashboard"))

    return render_template("dashboard.html", user=g.current_user)


@main_bp.route("/account-settings", methods=["GET", "POST"])
@login_required
def account_settings():
    user = g.current_user

    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower() or None
        phone_number = request.form.get("phone_number", "").strip()

        if not full_name or len(full_name) > 100:
            flash("Enter a valid name (maximum 100 characters).", "error")
            return render_template("account_settings.html", user=user)

        if not re.fullmatch(r"[6-9][0-9]{9}", phone_number):
            flash("Enter a valid 10-digit Indian mobile number.", "error")
            return render_template("account_settings.html", user=user)

        if email and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            flash("Enter a valid email address.", "error")
            return render_template("account_settings.html", user=user)

        existing_phone = User.query.filter(
            User.phone_number == phone_number,
            User.id != user.id
        ).first()

        if existing_phone:
            flash("This mobile number is already registered.", "error")
            return render_template("account_settings.html", user=user)

        if email:
            existing_email = User.query.filter(
                User.email == email,
                User.id != user.id
            ).first()

            if existing_email:
                flash("This email address is already registered.", "error")
                return render_template("account_settings.html", user=user)

        user.full_name = full_name
        user.email = email
        user.phone_number = phone_number

        try:
            db.session.commit()
            flash("Account settings updated successfully.", "success")
            return redirect(url_for("main.account_settings"))

        except IntegrityError:
            db.session.rollback()
            flash("Unable to update details. Check whether the email or mobile number is already used.", "error")

    return render_template("account_settings.html", user=user)
