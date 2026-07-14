"""
Model package. Importing this package registers every model class with
SQLAlchemy's metadata, which is required before db.create_all() is called.
"""
from app.models.user import User
from app.models.shopping_session import ShoppingSession
from app.models.product import Product
from app.models.detected_product import DetectedProduct
from app.models.bill import Bill
from app.models.bill_item import BillItem
from app.models.camera_log import CameraLog
from app.models.system_log import SystemLog

__all__ = [
    "User",
    "ShoppingSession",
    "Product",
    "DetectedProduct",
    "Bill",
    "BillItem",
    "CameraLog",
    "SystemLog",
]
