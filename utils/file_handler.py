"""
File handling utilities for the Image Augmentation application.
Manages saving, validating, and retrieving uploaded images.
"""
import os
import uuid
from werkzeug.utils import secure_filename
from PIL import Image


class FileHandler:
    """Handles file upload validation and storage."""

    def __init__(self, config: dict):
        self.upload_folder = config["UPLOAD_FOLDER"]
        self.allowed_extensions = config["ALLOWED_EXTENSIONS"]
        self.max_size = config["MAX_CONTENT_LENGTH"]

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def save_upload(self, file_storage) -> dict | None:
        """
        Validate and save a Werkzeug FileStorage object.

        Returns a dict with file metadata, or None on failure.
        """
        original_name = secure_filename(file_storage.filename)
        if not self._allowed(original_name):
            return None

        # Generate a unique filename to avoid collisions
        ext = original_name.rsplit(".", 1)[1].lower()
        unique_name = f"{uuid.uuid4().hex}.{ext}"
        save_path = os.path.join(self.upload_folder, unique_name)

        file_storage.save(save_path)

        # Collect basic image metadata
        try:
            with Image.open(save_path) as img:
                width, height = img.size
                mode = img.mode
                file_format = img.format or ext.upper()
        except Exception:
            width = height = 0
            mode = "unknown"
            file_format = ext.upper()

        file_size = os.path.getsize(save_path)

        return {
            "original_name": original_name,
            "saved_name": unique_name,
            "size_bytes": file_size,
            "width": width,
            "height": height,
            "mode": mode,
            "format": file_format,
            "url": f"/static/uploads/originals/{unique_name}",
        }

    def delete_file(self, filename: str, folder: str) -> bool:
        """Delete a file from the given folder. Returns True on success."""
        safe_name = secure_filename(filename)
        file_path = os.path.join(folder, safe_name)
        if os.path.exists(file_path):
            os.remove(file_path)
            return True
        return False

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _allowed(self, filename: str) -> bool:
        return (
            "." in filename
            and filename.rsplit(".", 1)[1].lower() in self.allowed_extensions
        )
