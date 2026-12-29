
import io
import uuid
from pathlib import Path

from PIL import (
    Image,
    ImageOps,
    UnidentifiedImageError
)


BASE_DIR = Path(__file__).resolve().parents[2]

PHOTO_FOLDER = (
    BASE_DIR / "private_storage" / "member_photos"
)

MAX_FILE_SIZE = 5 * 1024 * 1024
MAX_IMAGE_PIXELS = 25_000_000

Image.MAX_IMAGE_PIXELS = MAX_IMAGE_PIXELS


def save_member_photo(file):

    if not file or not file.filename:
        raise ValueError("Please select a photo.")

    file_data = file.read()

    if not file_data:
        raise ValueError("Selected file is empty.")

    if len(file_data) > MAX_FILE_SIZE:
        raise ValueError("Photo must be smaller than 5 MB.")

    try:
        image_stream = io.BytesIO(file_data)

        with Image.open(image_stream) as image:

            if image.format not in ("JPEG", "PNG", "WEBP"):
                raise ValueError(
                    "Only JPG, PNG and WEBP photos are allowed."
                )

            image.verify()

        image_stream.seek(0)

        with Image.open(image_stream) as image:

            image = ImageOps.exif_transpose(image)
            image = image.convert("RGB")

            PHOTO_FOLDER.mkdir(
                parents=True,
                exist_ok=True
            )

            filename = f"{uuid.uuid4().hex}.jpg"

            destination = PHOTO_FOLDER / filename

            image.save(
                destination,
                format="JPEG",
                quality=85,
                optimize=True
            )

        return filename

    except (
        UnidentifiedImageError,
        OSError,
        Image.DecompressionBombError
    ):
        raise ValueError(
            "The selected file is not a valid image."
        )


def delete_member_photo(filename):

    if not filename:
        return

    # Only accept generated UUID filenames.
    try:
        uuid.UUID(Path(filename).stem)
    except ValueError:
        return

    photo_path = PHOTO_FOLDER / filename

    if photo_path.is_file():
        photo_path.unlink()
