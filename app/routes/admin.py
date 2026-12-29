
from flask import (
    Blueprint,
    render_template,
    redirect,
    url_for,
    flash,
    request,
    abort
)

from app.extensions import db

from app.models import (
    User,
    FamilyProfile,
    FamilyMember,
    FamilyDocument
)

from app.routes.main import admin_required


admin_bp = Blueprint(
    "admin",
    __name__,
    url_prefix="/admin"
)


# ==========================================
# MASTER ADMIN DASHBOARD
# ==========================================

@admin_bp.route("/")
@admin_required
def dashboard():

    total_users = User.query.filter_by(
        role="user"
    ).count()

    total_families = FamilyProfile.query.count()

    total_members = FamilyMember.query.count()

    total_documents = FamilyDocument.query.count()

    active_users = User.query.filter_by(
        role="user",
        account_status="active"
    ).count()

    inactive_users = User.query.filter(
        User.role == "user",
        User.account_status != "active"
    ).count()

    recent_users = (
        User.query
        .filter_by(role="user")
        .order_by(User.created_at.desc())
        .limit(5)
        .all()
    )

    return render_template(
        "admin_dashboard.html",
        total_users=total_users,
        total_families=total_families,
        total_members=total_members,
        total_documents=total_documents,
        active_users=active_users,
        inactive_users=inactive_users,
        recent_users=recent_users
    )


# ==========================================
# VIEW ALL REGISTERED USERS
# ==========================================

@admin_bp.route("/users")
@admin_required
def users():

    all_users = (
        User.query
        .filter_by(role="user")
        .order_by(User.created_at.desc())
        .all()
    )

    return render_template(
        "admin_users.html",
        users=all_users
    )


# ==========================================
# VIEW INDIVIDUAL USER DETAILS
# ==========================================

@admin_bp.route("/users/<int:user_id>")
@admin_required
def user_detail(user_id):

    user = db.session.get(User, user_id)

    if not user or user.role != "user":
        abort(404)

    family_profile = FamilyProfile.query.filter_by(
        user_id=user.id
    ).first()

    members = []
    documents = []

    if family_profile:

        members = (
            FamilyMember.query
            .filter_by(
                family_profile_id=family_profile.id
            )
            .order_by(
                FamilyMember.created_at.desc()
            )
            .all()
        )

        documents = (
            FamilyDocument.query
            .filter_by(
                family_profile_id=family_profile.id
            )
            .order_by(
                FamilyDocument.uploaded_at.desc()
            )
            .all()
        )

    return render_template(
        "admin_user_detail.html",
        user=user,
        family_profile=family_profile,
        members=members,
        documents=documents
    )


# ==========================================
# ACTIVATE / DEACTIVATE USER ACCOUNT
# ==========================================

@admin_bp.route(
    "/users/<int:user_id>/status",
    methods=["POST"]
)
@admin_required
def update_user_status(user_id):

    user = db.session.get(User, user_id)

    if not user or user.role != "user":
        abort(404)

    new_status = (
        request.form.get("account_status")
        or request.form.get("status")
    )

    if new_status not in ["active", "inactive"]:

        flash(
            "Invalid account status.",
            "error"
        )

        return redirect(
            url_for("admin.users")
        )

    try:

        user.account_status = new_status

        db.session.commit()

        if new_status == "active":

            flash(
                f"{user.full_name}'s account activated successfully.",
                "success"
            )

        else:

            flash(
                f"{user.full_name}'s account deactivated successfully.",
                "success"
            )

    except Exception:

        db.session.rollback()

        flash(
            "Unable to update account status.",
            "error"
        )

    return redirect(
        url_for("admin.users")
    )
