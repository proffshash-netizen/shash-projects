"""Products table -- the catalogue managed from the Admin Panel."""
from datetime import datetime
from app.extensions import db
from app.models.mixins import TimestampMixin


class Product(db.Model, TimestampMixin):
    __tablename__ = "products"

    id = db.Column(db.Integer, primary_key=True)
    product_name = db.Column(db.String(120), nullable=False, index=True)
    # Maps a YOLO class name (e.g. "milk_packet") to this catalogue entry.
    detection_label = db.Column(db.String(120), nullable=False, unique=True, index=True)
    mrp = db.Column(db.Float, nullable=False)
    selling_price = db.Column(db.Float, nullable=False)
    category = db.Column(db.String(80), nullable=True, index=True)
    brand = db.Column(db.String(80), nullable=True)
    image_path = db.Column(db.String(255), nullable=True)
    stock = db.Column(db.Integer, default=0, nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)

    detected_entries = db.relationship("DetectedProduct", back_populates="product")
    bill_items = db.relationship("BillItem", back_populates="product")

    def __repr__(self):
        return f"<Product id={self.id} name={self.product_name!r} price={self.selling_price}>"

    def to_dict(self):
        return {
            "id": self.id,
            "product_name": self.product_name,
            "detection_label": self.detection_label,
            "mrp": self.mrp,
            "selling_price": self.selling_price,
            "category": self.category,
            "brand": self.brand,
            "image_path": self.image_path,
            "stock": self.stock,
            "is_active": self.is_active,
        }
