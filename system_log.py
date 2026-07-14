"""
Application configuration.

All configuration is environment-driven (see .env.example) so the same
codebase can run in development (SQLite) and production (PostgreSQL/MySQL)
without changing a single line of code -- only the DATABASE_URL changes.
"""
import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


class Config:
    """Base configuration shared by every environment."""

    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-me")

    # --- Database -----------------------------------------------------
    # Swapping this single URL is enough to move from SQLite to
    # PostgreSQL/MySQL. SQLAlchemy abstracts the dialect differences.
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL", f"sqlite:///{BASE_DIR / 'smart_grocery_cart.db'}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True}

    # --- Uploads --------------------------------------------------------
    UPLOAD_FOLDER = str(BASE_DIR / "uploads" / "products")
    RECEIPT_FOLDER = str(BASE_DIR / "receipts")
    MAX_CONTENT_LENGTH = 8 * 1024 * 1024  # 8 MB max upload
    ALLOWED_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}

    # --- Camera / Computer Vision ----------------------------------------
    CAMERA_INDEX = int(os.getenv("CAMERA_INDEX", 0))
    YOLO_MODEL_PATH = os.getenv("YOLO_MODEL_PATH", str(BASE_DIR / "weights" / "yolov8n.pt"))
    YOLO_CONFIDENCE_THRESHOLD = float(os.getenv("YOLO_CONFIDENCE_THRESHOLD", 0.45))
    YOLO_IOU_THRESHOLD = float(os.getenv("YOLO_IOU_THRESHOLD", 0.45))

    # --- Tracking ---------------------------------------------------------
    TRACKER_MAX_DISAPPEARED_FRAMES = int(os.getenv("TRACKER_MAX_DISAPPEARED_FRAMES", 30))
    TRACKER_DWELL_SECONDS = float(os.getenv("TRACKER_DWELL_SECONDS", 10))
    TRACKER_IOU_MATCH_THRESHOLD = float(os.getenv("TRACKER_IOU_MATCH_THRESHOLD", 0.3))

    # --- OCR ---------------------------------------------------------------
    TESSERACT_CMD = os.getenv("TESSERACT_CMD", "") or None

    # --- Shop / Invoice info ------------------------------------------------
    SHOP_NAME = os.getenv("SHOP_NAME", "Smart Grocery Cart Store")
    SHOP_ADDRESS = os.getenv("SHOP_ADDRESS", "123 Market Street, Commerce City")
    GST_NUMBER_PLACEHOLDER = "GSTIN: 00XXXXX0000X0XX"


class DevelopmentConfig(Config):
    DEBUG = True
    ENV = "development"


class ProductionConfig(Config):
    DEBUG = False
    ENV = "production"


class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = False


config_by_name = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
}


def get_config():
    env = os.getenv("FLASK_ENV", "development")
    return config_by_name.get(env, DevelopmentConfig)
