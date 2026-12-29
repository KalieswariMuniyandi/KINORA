
import hashlib
from pathlib import Path

from flask import (
    Blueprint, request, redirect, url_for, flash, g, send_file, abort
)
from sqlalchemy.exc import SQLAlchemyError

from app.extensions import db
from app.models import FamilyProfile, FamilyMember, FamilyDocument
from app.routes.main import login_required
from app.services.document_service import save_document, DOCUMENT_FOLDER


documents_bp = Blueprint("documents", __name__)

ALLOWED_CATEGORIES = {
    "Identity", "Education", "Medical", "Property", "Other"
}


def get_user_member(member_id):
    profile = FamilyProfile.query.filter_by(
        user_id=g.current_user.id
    ).first()

    if not profile:
        abort(404)

    member = FamilyMember.query.filter_by(
        id=member_id,
        family_profile_id=profile.id
    ).first()

    if not member:
        abort(404)

    return profile, member


def get_user_document(document_id):
    profile = FamilyProfile.query.filter_by(
        user_id=g.current_user.id
    ).first()

    if not profile:
        abort(404)

    document = FamilyDocument.query.filter_by(
        id=document_id,
        family_profile_id=profile.id,
        uploaded_by=g.current_user.id
    ).first()

    if not document:
        abort(404)

    return document


def get_document_path(document):
    stored_name = document.stored_filename

    if not stored_name or Path(stored_name).name != stored_name:
        abort(404)

    base_folder = DOCUMENT_FOLDER.resolve()
    file_path = (base_folder / stored_name).resolve()

    if file_path.parent != base_folder:
        abort(404)

    if not file_path.is_file():
        abort(404)

    return file_path


def calculate_sha256(file_path):
    sha256 = hashlib.sha256()

    with file_path.open("rb") as file:
        for chunk in iter(lambda: file.read(65536), b""):
            sha256.update(chunk)

    return sha256.hexdigest()


def verify_document_integrity(document, file_path):
    if not document.sha256_hash:
        # Do not silently trust documents without a saved hash.
        return False

    try:
        current_hash = calculate_sha256(file_path)
    except OSError:
        return False

    return current_hash == document.sha256_hash


def find_duplicate_document(member_id, new_hash):
    existing_documents = FamilyDocument.query.filter_by(
        member_id=member_id
    ).all()

    for existing in existing_documents:

        if existing.sha256_hash:
            if existing.sha256_hash == new_hash:
                return existing
            continue

        stored_name = existing.stored_filename

        if not stored_name or Path(stored_name).name != stored_name:
            continue

        base_folder = DOCUMENT_FOLDER.resolve()
        old_path = (base_folder / stored_name).resolve()

        if old_path.parent != base_folder or not old_path.is_file():
            continue

        try:
            old_hash = calculate_sha256(old_path)
            existing.sha256_hash = old_hash

            if old_hash == new_hash:
                return existing

        except OSError:
            continue

    return None


@documents_bp.route(
    "/family-members/<int:member_id>/documents/upload",
    methods=["POST"]
)
@login_required
def upload_document(member_id):

    profile, member = get_user_member(member_id)

    document_name = request.form.get(
        "document_name", ""
    ).strip()

    category = request.form.get(
        "category", ""
    ).strip()

    uploaded_file = request.files.get("document_file")

    if not document_name or not category:
        flash("Document name and category are required.", "error")
        return redirect(url_for("members.member_list"))

    if len(document_name) > 150:
        flash("Document name is too long.", "error")
        return redirect(url_for("members.member_list"))

    if category not in ALLOWED_CATEGORIES:
        flash("Please select a valid document category.", "error")
        return redirect(url_for("members.member_list"))

    saved = None

    try:
        saved = save_document(uploaded_file)

        new_file_path = DOCUMENT_FOLDER / saved["stored_filename"]
        new_hash = calculate_sha256(new_file_path)

        duplicate = find_duplicate_document(member.id, new_hash)

        if duplicate:
            db.session.commit()
            new_file_path.unlink(missing_ok=True)

            flash(
                "This document has already been uploaded for this family member.",
                "error"
            )
            return redirect(url_for("members.member_list"))

        document = FamilyDocument(
            family_profile_id=profile.id,
            member_id=member.id,
            uploaded_by=g.current_user.id,
            document_name=document_name,
            category=category,
            original_filename=saved["original_filename"],
            stored_filename=saved["stored_filename"],
            file_type=saved["file_type"],
            file_size=saved["file_size"],
            sha256_hash=new_hash
        )

        db.session.add(document)
        db.session.commit()

        flash("Document uploaded successfully.", "success")

    except ValueError as error:
        db.session.rollback()
        flash(str(error), "error")

    except Exception:
        db.session.rollback()

        if saved:
            file_path = DOCUMENT_FOLDER / saved["stored_filename"]
            try:
                file_path.unlink(missing_ok=True)
            except OSError:
                pass

        flash("Unable to upload document. Please try again.", "error")

    return redirect(url_for("members.member_list"))


@documents_bp.route("/documents/<int:document_id>/preview")
@login_required
def preview_document(document_id):

    document = get_user_document(document_id)
    path = get_document_path(document)

    if not verify_document_integrity(document, path):
        abort(409, description="Document integrity verification failed.")

    response = send_file(
        path,
        mimetype=document.file_type,
        as_attachment=False,
        download_name=document.original_filename,
        conditional=True
    )

    response.headers["Cache-Control"] = "private, no-store, max-age=0"
    response.headers["X-Content-Type-Options"] = "nosniff"

    return response


@documents_bp.route("/documents/<int:document_id>/download")
@login_required
def download_document(document_id):

    document = get_user_document(document_id)
    path = get_document_path(document)

    if not verify_document_integrity(document, path):
        abort(409, description="Document integrity verification failed.")

    response = send_file(
        path,
        mimetype="application/octet-stream",
        as_attachment=True,
        download_name=document.original_filename,
        conditional=True
    )

    response.headers["Cache-Control"] = "private, no-store, max-age=0"
    response.headers["X-Content-Type-Options"] = "nosniff"

    return response


@documents_bp.route(
    "/documents/<int:document_id>/edit",
    methods=["POST"]
)
@login_required
def edit_document(document_id):

    document = get_user_document(document_id)

    new_name = request.form.get(
        "document_name", ""
    ).strip()

    new_category = request.form.get(
        "category", ""
    ).strip()

    if not new_name or len(new_name) > 150:
        flash("Please enter a valid document name.", "error")
        return redirect(url_for("members.member_list"))

    if new_category not in ALLOWED_CATEGORIES:
        flash("Please select a valid document category.", "error")
        return redirect(url_for("members.member_list"))

    try:
        document.document_name = new_name
        document.category = new_category

        db.session.commit()

        flash("Document details updated successfully.", "success")

    except SQLAlchemyError:
        db.session.rollback()
        flash("Unable to update document details.", "error")

    return redirect(url_for("members.member_list"))


@documents_bp.route(
    "/documents/<int:document_id>/delete",
    methods=["POST"]
)
@login_required
def delete_document(document_id):

    document = get_user_document(document_id)

    try:
        path = get_document_path(document)

        db.session.delete(document)
        db.session.commit()

        try:
            path.unlink(missing_ok=True)
        except OSError:
            flash(
                "Document record deleted, but stored file cleanup failed.",
                "error"
            )
            return redirect(url_for("members.member_list"))

        flash("Document deleted successfully.", "success")

    except SQLAlchemyError:
        db.session.rollback()
        flash("Unable to delete document. Please try again.", "error")

    return redirect(url_for("members.member_list"))
