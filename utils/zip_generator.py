"""
ZIP archive generator for augmented image downloads.
"""
import os
import zipfile
import tempfile


class ZipGenerator:
    """Creates ZIP archives of augmented images."""

    def __init__(self, augmented_folder: str):
        self.augmented_folder = augmented_folder

    def create_zip(self, filenames: list[str], session_id: str) -> str | None:
        """
        Bundle the given filenames (relative to augmented_folder) into a ZIP.

        Returns the path to the temporary ZIP file, or None on failure.
        """
        try:
            tmp = tempfile.NamedTemporaryFile(
                delete=False, suffix=".zip", prefix=f"aug_{session_id[:8]}_"
            )
            tmp.close()

            with zipfile.ZipFile(tmp.name, "w", zipfile.ZIP_DEFLATED) as zf:
                for fname in filenames:
                    fpath = os.path.join(self.augmented_folder, fname)
                    if os.path.exists(fpath):
                        zf.write(fpath, arcname=fname)

            return tmp.name
        except Exception as exc:
            print(f"[ZipGenerator] Error: {exc}")
            return None
