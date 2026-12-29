
from pathlib import Path
from uuid import uuid4
from io import BytesIO

from werkzeug.utils import secure_filename
from PIL import Image, UnidentifiedImageError


# KINORA project folder
BASE_DIR = Path(__file__).resolve().parents[2]

# Private document storage
DOCUMENT_FOLDER = (
    BASE_DIR / "private_storage" / "family_documents"
)

MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB

ALLOWED_EXTENSIONS = {
    ".pdf",
    ".jpg",
    ".jpeg",
    ".png",
    ".webp"
}


def validate_document(file):
    if not file or not file.filename:
        raise ValueError("Please select a document.")

    original_filename = secure_filename(file.filename)

    if not original_filename:
        raise ValueError("Invalid filename.")

    extension = Path(original_filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise ValueError(
            "Only PDF, JPG, JPEG, PNG and WEBP files are allowed."
        )

    content = file.stream.read(MAX_FILE_SIZE + 1)
    file.stream.seek(0)

    if not content:
        raise ValueError("The selected file is empty.")

    if len(content) > MAX_FILE_SIZE:
        raise ValueError("Maximum file size is 5 MB.")

    # Validate PDF signature
    if extension == ".pdf":
        if not content.startswith(b"%PDF-"):
            raise ValueError("Invalid PDF document.")

        return content, "application/pdf", extension

    # Validate image content
    try:
        image = Image.open(BytesIO(content))

        detected_format = image.format
        image.verify()

    except (UnidentifiedImageError, OSError, ValueError):
        raise ValueError("Invalid image document.")

    allowed_formats = {
        "JPEG": (".jpg", ".jpeg"),
        "PNG": (".png",),
        "WEBP": (".webp",)
    }

    if extension not in allowed_formats.get(detected_format, ()):
        raise ValueError("File extension does not match its content.")

    mime_types = {
        "JPEG": "image/jpeg",
        "PNG": "image/png",
        "WEBP": "image/webp"
    }

    return content, mime_types[detected_format], extension


def save_document(file):
    content, mime_type, extension = validate_document(file)

    DOCUMENT_FOLDER.mkdir(
        parents=True,
        exist_ok=True
    )

    stored_filename = f"{uuid4().hex}{extension}"

    file_path = DOCUMENT_FOLDER / stored_filename

    try:
        with file_path.open("xb") as document:
            document.write(content)

    except OSError:
        raise ValueError("Unable to save the document.")

    return {
        "stored_filename": stored_filename,
        "original_filename": secure_filename(file.filename),
        "file_type": mime_type,
        "file_size": len(content)
    }
