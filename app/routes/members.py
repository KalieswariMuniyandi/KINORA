
from datetime import date
from functools import wraps
from pathlib import Path
from collections import defaultdict

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    session,
    abort
)

from app.extensions import db

from app.models import (
    User,
    FamilyProfile,
    FamilyMember,
    FamilyDocument
)

from app.services.member_photo_service import (
    save_member_photo,
    delete_member_photo,
    PHOTO_FOLDER
)

from app.services.document_service import DOCUMENT_FOLDER


members_bp = Blueprint("members", __name__)


# -----------------------------------------
# LOGIN PROTECTION
# -----------------------------------------

def member_login_required(view):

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


# -----------------------------------------
# CURRENT USER PROFILE
# -----------------------------------------

def get_current_profile():

    user_id = session.get("user_id")

    if not user_id:
        return None

    return FamilyProfile.query.filter_by(
        user_id=user_id
    ).first()


# -----------------------------------------
# SAFE PRIVATE FILE PATH
# -----------------------------------------

def get_safe_private_file(folder, filename):

    if not filename:
        return None

    if Path(filename).name != filename:
        return None

    base_folder = folder.resolve()
    file_path = (base_folder / filename).resolve()

    if file_path.parent != base_folder:
        return None

    return file_path


# -----------------------------------------
# VALIDATE MEMBER FORM
# -----------------------------------------

def validate_member_form():

    full_name = request.form.get(
        "full_name", ""
    ).strip()

    relationship = request.form.get(
        "relationship", ""
    ).strip()

    dob_text = request.form.get(
        "date_of_birth", ""
    ).strip()

    contact_number = request.form.get(
        "contact_number", ""
    ).strip()

    education = request.form.get(
        "education", ""
    ).strip()

    occupation = request.form.get(
        "occupation", ""
    ).strip()

    about = request.form.get(
        "about", ""
    ).strip()

    if not full_name or len(full_name) > 100:
        raise ValueError("Enter a valid member name.")

    if not relationship or len(relationship) > 50:
        raise ValueError("Enter a valid relationship.")

    dob = None

    if dob_text:
        try:
            dob = date.fromisoformat(dob_text)

            if dob > date.today():
                raise ValueError

        except ValueError:
            raise ValueError("Enter a valid date of birth.")

    if contact_number and not (
        len(contact_number) == 10
        and contact_number.isdigit()
        and contact_number[0] in "6789"
    ):
        raise ValueError(
            "Enter a valid 10-digit mobile number."
        )

    if (
        len(education) > 150
        or len(occupation) > 150
        or len(about) > 5000
    ):
        raise ValueError("One or more fields are too long.")

    return {
        "full_name": full_name,
        "relationship": relationship,
        "date_of_birth": dob,
        "contact_number": (
            "+91" + contact_number
            if contact_number else None
        ),
        "education": education or None,
        "occupation": occupation or None,
        "about": about or None
    }


# -----------------------------------------
# FAMILY MEMBERS LIST
# -----------------------------------------

@members_bp.route("/family-members")
@member_login_required
def member_list():

    profile = get_current_profile()

    if not profile:
        flash(
            "Please create your family profile first.",
            "error"
        )
        return redirect(url_for("family.profile"))

    members = FamilyMember.query.filter_by(
        family_profile_id=profile.id
    ).order_by(
        FamilyMember.full_name.asc()
    ).all()

    documents = FamilyDocument.query.filter_by(
        family_profile_id=profile.id,
        uploaded_by=session["user_id"]
    ).order_by(
        FamilyDocument.uploaded_at.desc()
    ).all()

    documents_by_member = defaultdict(list)

    for document in documents:
        documents_by_member[document.member_id].append(
            document
        )

    return render_template(
        "members.html",
        members=members,
        documents_by_member=documents_by_member
    )


# -----------------------------------------
# ADD FAMILY MEMBER
# -----------------------------------------

@members_bp.route(
    "/family-members/add",
    methods=["GET", "POST"]
)
@member_login_required
def add_member():

    profile = get_current_profile()

    if not profile:
        flash(
            "Please create your family profile first.",
            "error"
        )
        return redirect(url_for("family.profile"))

    if request.method == "POST":

        saved_photo = None

        try:

            data = validate_member_form()

            photo = request.files.get("profile_photo")

            if photo and photo.filename:
                saved_photo = save_member_photo(photo)

            member = FamilyMember(
                family_profile_id=profile.id,
                full_name=data["full_name"],
                relationship=data["relationship"],
                date_of_birth=data["date_of_birth"],
                contact_number=data["contact_number"],
                education=data["education"],
                occupation=data["occupation"],
                about=data["about"],
                profile_photo=saved_photo
            )

            db.session.add(member)
            db.session.commit()

            flash(
                "Family member added successfully!",
                "success"
            )

            return redirect(
                url_for("members.member_list")
            )

        except ValueError as error:

            db.session.rollback()

            if saved_photo:
                delete_member_photo(saved_photo)

            flash(str(error), "error")

        except Exception:

            db.session.rollback()

            if saved_photo:
                delete_member_photo(saved_photo)

            flash(
                "Unable to add member. Please try again.",
                "error"
            )

    return render_template(
        "member_form.html",
        member=None
    )


# -----------------------------------------
# EDIT FAMILY MEMBER
# -----------------------------------------

@members_bp.route(
    "/family-members/<int:member_id>/edit",
    methods=["GET", "POST"]
)
@member_login_required
def edit_member(member_id):

    profile = get_current_profile()

    if not profile:
        flash("Family profile not found.", "error")
        return redirect(url_for("family.profile"))

    member = FamilyMember.query.filter_by(
        id=member_id,
        family_profile_id=profile.id
    ).first_or_404()

    if request.method == "POST":

        new_photo = None
        old_photo = member.profile_photo

        try:

            data = validate_member_form()

            photo = request.files.get("profile_photo")

            if photo and photo.filename:
                new_photo = save_member_photo(photo)

            member.full_name = data["full_name"]
            member.relationship = data["relationship"]
            member.date_of_birth = data["date_of_birth"]
            member.contact_number = data["contact_number"]
            member.education = data["education"]
            member.occupation = data["occupation"]
            member.about = data["about"]

            if new_photo:
                member.profile_photo = new_photo

            db.session.commit()

            if new_photo and old_photo:
                delete_member_photo(old_photo)

            flash(
                "Family member updated successfully!",
                "success"
            )

            return redirect(
                url_for("members.member_list")
            )

        except ValueError as error:

            db.session.rollback()

            if new_photo:
                delete_member_photo(new_photo)

            flash(str(error), "error")

        except Exception:

            db.session.rollback()

            if new_photo:
                delete_member_photo(new_photo)

            flash(
                "Unable to update member. Please try again.",
                "error"
            )

    return render_template(
        "member_form.html",
        member=member
    )


# -----------------------------------------
# DELETE FAMILY MEMBER
# -----------------------------------------

@members_bp.route(
    "/family-members/<int:member_id>/delete",
    methods=["POST"]
)
@member_login_required
def delete_member(member_id):

    profile = get_current_profile()

    if not profile:
        flash("Family profile not found.", "error")
        return redirect(url_for("family.profile"))

    member = FamilyMember.query.filter_by(
        id=member_id,
        family_profile_id=profile.id
    ).first_or_404()

    documents = FamilyDocument.query.filter_by(
        member_id=member.id,
        family_profile_id=profile.id,
        uploaded_by=session["user_id"]
    ).all()

    document_files = [
        document.stored_filename
        for document in documents
    ]

    old_photo = member.profile_photo

    try:

        for document in documents:
            db.session.delete(document)

        db.session.delete(member)

        db.session.commit()

    except Exception:

        db.session.rollback()

        flash(
            "Unable to delete member. Please try again.",
            "error"
        )

        return redirect(url_for("members.member_list"))

    # Delete files only after successful database commit.
    for filename in document_files:

        file_path = get_safe_private_file(
            DOCUMENT_FOLDER,
            filename
        )

        if file_path and file_path.is_file():

            try:
                file_path.unlink()
            except OSError:
                pass

    if old_photo:
        try:
            delete_member_photo(old_photo)
        except OSError:
            pass

    flash(
        "Family member and associated documents deleted.",
        "success"
    )

    return redirect(
        url_for("members.member_list")
    )


# -----------------------------------------
# PRIVATE MEMBER PHOTO
# -----------------------------------------

@members_bp.route(
    "/family-members/<int:member_id>/photo"
)
@member_login_required
def member_photo(member_id):

    profile = get_current_profile()

    if not profile:
        abort(404)

    member = FamilyMember.query.filter_by(
        id=member_id,
        family_profile_id=profile.id
    ).first_or_404()

    if not member.profile_photo:
        abort(404)

    photo_path = get_safe_private_file(
        PHOTO_FOLDER,
        member.profile_photo
    )

    if not photo_path or not photo_path.is_file():
        abort(404)

    from flask import send_file

    response = send_file(
        photo_path,
        mimetype="image/jpeg",
        as_attachment=False
    )

    response.headers["Cache-Control"] = (
        "private, no-store, max-age=0"
    )

    response.headers["X-Content-Type-Options"] = "nosniff"

    return response
