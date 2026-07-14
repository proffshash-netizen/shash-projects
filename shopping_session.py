"""
DetectedProducts table.

Each row represents one *tracked* physical object inside the cart during a
session (identified by tracking_id). Quantity is incremented/decremented as
the tracker sees the object appear/disappear -- this is what allows the
running bill to go up when an item is added and down when it is removed.
"""
from datetime import datetime
from app.extensions import db
from app.models.mixins import TimestampMixin


class DetectedProduct(db.Model, TimestampMixin):
    __tablename__ = "detected_products"

    id = db.Column(db.Integer, primary_key=True)
    tracking_id = db.Column(db.Integer, nullable=False, index=True)
    session_id = db.Column(
        db.Integer, db.ForeignKey("shopping_sessions.id"), nullable=False, index=True
    )
    product_id = db.Column(db.Integer, db.ForeignKey("products.id"), nullable=False, index=True)
    quantity = db.Column(db.Integer, default=1, nullable=False)
    confidence = db.Column(db.Float, nullable=False)
    is_in_cart = db.Column(db.Boolean, default=True, nullable=False)
    detected_time = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_time = db.Column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    session = db.relationship("ShoppingSession", back_populates="detected_products")
    product = db.relationship("Product", back_populates="detected_entries")

    __table_args__ = (
        db.Index("ix_detected_products_session_tracking", "session_id", "tracking_id"),
    )

    def __repr__(self):
        return (
            f"<DetectedProduct id={self.id} tracking_id={self.tracking_id} "
            f"product_id={self.product_id} qty={self.quantity} in_cart={self.is_in_cart}>"
        )
