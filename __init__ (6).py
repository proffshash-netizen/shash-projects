"""BillItems table -- line items belonging to a Bill."""
from app.extensions import db
from app.models.mixins import TimestampMixin


class BillItem(db.Model, TimestampMixin):
    __tablename__ = "bill_items"

    id = db.Column(db.Integer, primary_key=True)
    bill_id = db.Column(db.Integer, db.ForeignKey("bills.id"), nullable=False, index=True)
    product_id = db.Column(db.Integer, db.ForeignKey("products.id"), nullable=False, index=True)
    quantity = db.Column(db.Integer, nullable=False)
    unit_price = db.Column(db.Float, nullable=False)
    total_price = db.Column(db.Float, nullable=False)

    bill = db.relationship("Bill", back_populates="items")
    product = db.relationship("Product", back_populates="bill_items")

    def __repr__(self):
        return f"<BillItem product_id={self.product_id} qty={self.quantity} total={self.total_price}>"
