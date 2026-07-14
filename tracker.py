"""Bills table -- one finalised (or running) bill per shopping session."""
from datetime import datetime
from app.extensions import db
from app.models.mixins import TimestampMixin


class Bill(db.Model, TimestampMixin):
    __tablename__ = "bills"

    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(
        db.Integer, db.ForeignKey("shopping_sessions.id"), nullable=False, unique=True, index=True
    )
    total_quantity = db.Column(db.Integer, default=0, nullable=False)
    total_unique_products = db.Column(db.Integer, default=0, nullable=False)
    subtotal = db.Column(db.Float, default=0.0, nullable=False)
    gst_amount = db.Column(db.Float, default=0.0, nullable=False)
    grand_total = db.Column(db.Float, default=0.0, nullable=False)
    is_finalized = db.Column(db.Boolean, default=False, nullable=False)
    finalized_at = db.Column(db.DateTime, nullable=True)
    receipt_path = db.Column(db.String(255), nullable=True)

    session = db.relationship("ShoppingSession", back_populates="bill")
    items = db.relationship("BillItem", back_populates="bill", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Bill id={self.id} session_id={self.session_id} grand_total={self.grand_total}>"
