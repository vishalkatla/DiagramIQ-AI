import io
import os
import uuid
from PIL import Image, ImageOps, UnidentifiedImageError
from werkzeug.utils import secure_filename

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png"}
MAX_DIMENSION = 1600  # Maximum width or height in pixels after safe resizing


class ImageValidationError(Exception):
    """Custom error raised when an uploaded image is invalid or unsupported."""
    pass


def get_max_upload_bytes() -> int:
    """Read MAX_UPLOAD_MB from .env (defaults to 15 MB)."""
    try:
        max_mb = float(os.getenv("MAX_UPLOAD_MB", "15"))
    except ValueError:
        max_mb = 15.0
    return int(max_mb * 1024 * 1024)


def validate_and_process_image(file_storage, upload_folder: str) -> dict:
    """
    Validates an uploaded Flask FileStorage object, safely resizes it if huge,
    saves a temporary copy in upload_folder, and returns image metadata + bytes.
    """
    if file_storage is None or not file_storage.filename:
        raise ImageValidationError("No image file was selected. Please upload a JPG or PNG diagram.")

    original_name = secure_filename(file_storage.filename)
    _, ext = os.path.splitext(original_name.lower())

    if ext not in ALLOWED_EXTENSIONS:
        raise ImageValidationError(
            "Unsupported file type. Please upload a JPG, JPEG, or PNG image."
        )

    # Read raw bytes from the uploaded file stream
    raw_bytes = file_storage.read()
    if not raw_bytes:
        raise ImageValidationError("The uploaded file is empty.")

    max_bytes = get_max_upload_bytes()
    if len(raw_bytes) > max_bytes:
        max_mb = round(max_bytes / (1024 * 1024), 1)
        raise ImageValidationError(
            f"Image is too large. Maximum allowed size is {max_mb} MB."
        )

    # Step 1: Verify the file is a real, non-corrupted image (not a renamed .txt/.exe)
    try:
        verify_stream = io.BytesIO(raw_bytes)
        with Image.open(verify_stream) as img_check:
            img_check.verify()
    except (UnidentifiedImageError, OSError, ValueError):
        raise ImageValidationError(
            "This file appears to be corrupted or is not a valid image."
        )

    # Step 2: Re-open to fix phone rotation (EXIF) and resize safely if too large
    try:
        process_stream = io.BytesIO(raw_bytes)
        with Image.open(process_stream) as img:
            img = ImageOps.exif_transpose(img)

            # Resize only if larger than MAX_DIMENSION, keeping original aspect ratio
            if img.width > MAX_DIMENSION or img.height > MAX_DIMENSION:
                img.thumbnail((MAX_DIMENSION, MAX_DIMENSION), Image.Resampling.LANCZOS)

            output_buffer = io.BytesIO()

            if ext == ".png":
                if img.mode not in ("RGB", "RGBA"):
                    img = img.convert("RGBA")
                img.save(output_buffer, format="PNG", optimize=True)
                mime_type = "image/png"
                final_ext = ".png"
            else:
                if img.mode != "RGB":
                    img = img.convert("RGB")
                img.save(output_buffer, format="JPEG", quality=90, optimize=True)
                mime_type = "image/jpeg"
                final_ext = ".jpg"

            processed_bytes = output_buffer.getvalue()
            final_width, final_height = img.size
    except Exception:
        raise ImageValidationError(
            "Could not process this image. Please try saving it again as JPG or PNG."
        )

    # Step 3: Save a temporary copy with a safe random filename
    os.makedirs(upload_folder, exist_ok=True)
    safe_filename = f"{uuid.uuid4().hex}{final_ext}"
    saved_path = os.path.join(upload_folder, safe_filename)

    with open(saved_path, "wb") as f:
        f.write(processed_bytes)

    return {
        "saved_path": saved_path,
        "filename": safe_filename,
        "mime_type": mime_type,
        "image_bytes": processed_bytes,
        "width": final_width,
        "height": final_height,
        "size_bytes": len(processed_bytes),
    }


def cleanup_file(file_path: str) -> None:
    """Safely deletes a temporary file if it exists."""
    if file_path and os.path.isfile(file_path):
        try:
            os.remove(file_path)
        except OSError:
            pass