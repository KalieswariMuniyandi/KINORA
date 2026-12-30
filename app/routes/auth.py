
import re
import hmac

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    session,
    current_app,
    abort
)
from sqlalchemy.exc import IntegrityError

from app.extensions import db, limiter
from app.models import User


auth_bp = Blueprint("auth", __name__)


# --------------------------------------------------
# USER REGISTRATION
# --------------------------------------------------

@auth_bp.route("/register", methods=["GET", "POST"])
@limiter.limit("5 per hour", methods=["POST"])
def register():

    if request.method == "POST":

        full_name = request.form.get(
            "full_name", ""
        ).strip()

        email = request.form.get(
            "email", ""
        ).strip().lower()

        mobile_number = request.form.get(
            "mobile_number", ""
        ).strip()

        password = request.form.get("password", "")

        confirm_password = request.form.get(
            "confirm_password", ""
        )

        if not full_name or len(full_name) > 100:
            flash("Please enter a valid full name.", "error")
            return render_template("register.html")

        if not re.fullmatch(r"[6-9][0-9]{9}", mobile_number):
            flash(
                "Please enter a valid 10-digit Indian mobile number.",
                "error"
            )
            return render_template("register.html")

        phone_number = "+91" + mobile_number

        if email:
            email_pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

            if not re.fullmatch(email_pattern, email):
                flash(
                    "Please enter a valid email address.",
                    "error"
                )
                return render_template("register.html")

        if len(password) < 12 or len(password) > 128:
            flash(
                "Password must contain 12 to 128 characters.",
                "error"
            )
            return render_template("register.html")

        if password != confirm_password:
            flash("Passwords do not match.", "error")
            return render_template("register.html")

        existing_user = User.query.filter_by(
            phone_number=phone_number
        ).first()

        if existing_user:
            flash(
                "An account with this mobile number already exists.",
                "error"
            )
            return render_template("register.html")

        if email:
            existing_email = User.query.filter_by(
                email=email
            ).first()

            if existing_email:
                flash(
                    "An account with this email already exists.",
                    "error"
                )
                return render_template("register.html")

        # Public registration can ONLY create normal users.
        new_user = User(
            full_name=full_name,
            email=email or None,
            phone_number=phone_number,
            is_phone_verified=False,
            role="user",
            account_status="active"
        )

        new_user.set_password(password)

        try:
            db.session.add(new_user)
            db.session.commit()

            flash(
                "Registration successful. Please log in.",
                "success"
            )

            return redirect(url_for("auth.login"))

        except IntegrityError:
            db.session.rollback()

            flash(
                "This mobile number or email is already registered.",
                "error"
            )

            return render_template("register.html")

        except Exception:
            db.session.rollback()

            flash(
                "Something went wrong. Please try again.",
                "error"
            )

            return render_template("register.html")

    return render_template("register.html")


# --------------------------------------------------
# ONE-TIME MASTER ADMIN CREATION
# --------------------------------------------------

@auth_bp.route(
    "/master-admin-setup",
    methods=["GET", "POST"]
)
@limiter.limit("3 per hour", methods=["POST"])
def master_admin_setup():

    setup_key = current_app.config.get(
        "MASTER_ADMIN_SETUP_KEY"
    )

    # Setup must remain unavailable without a secret key.
    if not setup_key:
        abort(404)

    # Only one Master Admin can be created through setup.
    existing_admin = User.query.filter_by(
        role="master_admin"
    ).first()

    if existing_admin:
        flash(
            "Master Admin setup has already been completed.",
            "error"
        )
        return redirect(url_for("auth.login"))

    if request.method == "POST":

        supplied_key = request.form.get(
            "setup_key", ""
        )

        if not hmac.compare_digest(
            str(setup_key),
            str(supplied_key)
        ):
            flash(
                "Invalid setup key.",
                "error"
            )
            return render_template("master_admin_setup.html")

        full_name = request.form.get(
            "full_name", ""
        ).strip()

        mobile_number = request.form.get(
            "mobile_number", ""
        ).strip()

        email = request.form.get(
            "email", ""
        ).strip().lower()

        password = request.form.get(
            "password", ""
        )

        confirm_password = request.form.get(
            "confirm_password", ""
        )

        if not full_name or len(full_name) > 100:
            flash("Enter a valid full name.", "error")
            return render_template("master_admin_setup.html")

        if not re.fullmatch(r"[6-9][0-9]{9}", mobile_number):
            flash("Enter a valid 10-digit mobile number.", "error")
            return render_template("master_admin_setup.html")

        if len(password) < 12 or len(password) > 128:
            flash(
                "Password must contain 12 to 128 characters.",
                "error"
            )
            return render_template("master_admin_setup.html")

        if password != confirm_password:
            flash("Passwords do not match.", "error")
            return render_template("master_admin_setup.html")

        if email:
            email_pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

            if not re.fullmatch(email_pattern, email):
                flash("Enter a valid email address.", "error")
                return render_template("master_admin_setup.html")

        phone_number = "+91" + mobile_number

        if User.query.filter_by(
            phone_number=phone_number
        ).first():
            flash(
                "This mobile number is already registered.",
                "error"
            )
            return render_template("master_admin_setup.html")

        if email and User.query.filter_by(email=email).first():
            flash(
                "This email is already registered.",
                "error"
            )
            return render_template("master_admin_setup.html")

        # Check again immediately before creation.
        if User.query.filter_by(role="master_admin").first():
            flash(
                "A Master Admin already exists.",
                "error"
            )
            return redirect(url_for("auth.login"))

        new_admin = User(
            full_name=full_name,
            email=email or None,
            phone_number=phone_number,
            is_phone_verified=False,
            role="master_admin",
            account_status="active"
        )

        new_admin.set_password(password)

        try:
            db.session.add(new_admin)
            db.session.commit()

            flash(
                "Master Admin account created. Please log in.",
                "success"
            )

            return redirect(url_for("auth.login"))

        except IntegrityError:
            db.session.rollback()

            flash(
                "This mobile number or email is already registered.",
                "error"
            )

        except Exception:
            db.session.rollback()

            flash(
                "Unable to create Master Admin account.",
                "error"
            )

    return render_template("master_admin_setup.html")


# --------------------------------------------------
# OTP TEMPORARILY POSTPONED
# --------------------------------------------------

@auth_bp.route("/verify-otp", methods=["GET", "POST"])
def verify_otp():

    flash(
        "Mobile OTP verification is temporarily unavailable.",
        "error"
    )

    return redirect(url_for("auth.login"))


@auth_bp.route("/resend-otp", methods=["POST"])
def resend_otp():

    flash(
        "Mobile OTP verification is temporarily unavailable.",
        "error"
    )

    return redirect(url_for("auth.login"))


# --------------------------------------------------
# USER AND MASTER ADMIN LOGIN
# --------------------------------------------------

@auth_bp.route("/login", methods=["GET", "POST"])
@limiter.limit("10 per 15 minutes", methods=["POST"])
def login():

    if request.method == "POST":

        mobile_number = request.form.get(
            "mobile_number", ""
        ).strip()

        password = request.form.get("password", "")

        if not re.fullmatch(r"[6-9][0-9]{9}", mobile_number):
            flash(
                "Please enter a valid mobile number and password.",
                "error"
            )

            return render_template("login.html")

        phone_number = "+91" + mobile_number

        user = User.query.filter_by(
            phone_number=phone_number
        ).first()

        if not user or not user.check_password(password):
            flash(
                "Invalid mobile number or password.",
                "error"
            )

            return render_template("login.html")

        if user.account_status != "active":
            flash(
                "Your account is not currently active.",
                "error"
            )

            return render_template("login.html")

        session.clear()
        session.permanent = True

        session["user_id"] = user.id
        session["role"] = user.role

        flash("Login successful.", "success")

        if user.role == "master_admin":
            return redirect(url_for("admin.dashboard"))

        return redirect(url_for("main.dashboard"))

    return render_template("login.html")


# --------------------------------------------------
# LOGOUT
# --------------------------------------------------

@auth_bp.route("/logout", methods=["POST"])
def logout():

    session.clear()

    flash(
        "You have been logged out successfully.",
        "success"
    )

    return redirect(url_for("auth.login"))
