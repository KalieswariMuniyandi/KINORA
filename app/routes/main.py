
from functools import wraps

from flask import (
    Blueprint,
    render_template,
    session,
    redirect,
    url_for,
    flash,
    g
)

from app.extensions import db
from app.models import User


main_bp = Blueprint("main", __name__)


# -----------------------------------------
# LOGIN REQUIRED
# -----------------------------------------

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

            flash(
                "Your session is invalid. Please log in again.",
                "error"
            )

            return redirect(url_for("auth.login"))

        g.current_user = user

        return view(*args, **kwargs)

    return wrapped_view


# -----------------------------------------
# MASTER ADMIN REQUIRED
# -----------------------------------------

def admin_required(view):

    @wraps(view)
    @login_required
    def wrapped_view(*args, **kwargs):

        if g.current_user.role != "master_admin":

            flash(
                "You do not have permission to access this page.",
                "error"
            )

            return redirect(url_for("main.dashboard"))

        return view(*args, **kwargs)

    return wrapped_view


# -----------------------------------------
# HOME PAGE
# -----------------------------------------

@main_bp.route("/")
def home():

    if session.get("user_id"):

        user = db.session.get(
            User,
            session.get("user_id")
        )

        if user and user.account_status == "active":

            if user.role == "master_admin":
                return redirect(url_for("admin.dashboard"))

            return redirect(url_for("main.dashboard"))

        session.clear()

    return render_template("index.html")


# -----------------------------------------
# USER DASHBOARD
# -----------------------------------------

@main_bp.route("/dashboard")
@login_required
def dashboard():

    # Master Admin should not use the normal user dashboard
    if g.current_user.role == "master_admin":
        return redirect(url_for("admin.dashboard"))

    return render_template(
        "dashboard.html",
        user=g.current_user
    )
