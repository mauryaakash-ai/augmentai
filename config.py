"""
Configuration settings for the Image Augmentation Flask application.
"""
import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    """Base configuration class."""

    SECRET_KEY = os.environ.get("SECRET_KEY", "augment-secret-key-2024")

    # Database
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", f"sqlite:///{os.path.join(BASE_DIR, 'augmentation.db')}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Upload settings
    UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads", "originals")
    AUGMENTED_FOLDER = os.path.join(BASE_DIR, "static", "uploads", "augmented")
    LABELED_FOLDER = os.path.join(BASE_DIR, "static", "uploads", "labeled")
    MAX_CONTENT_LENGTH = 64 * 1024 * 1024  # 64 MB max upload (supports large ZIPs)
    ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "bmp"}
    ALLOWED_ARCHIVE_EXTENSIONS = {"zip"}

    # Augmentation defaults
    DEFAULT_COPIES = 5
    MAX_COPIES = 50


class DevelopmentConfig(Config):
    DEBUG = True


class ProductionConfig(Config):
    DEBUG = False


config = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "default": DevelopmentConfig,
}
