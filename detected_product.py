"""
Billing service -- pure business logic for turning tracked objects into a
running bill. Kept separate from Flask routes and from the vision pipeline
so it is independently unit-testable (see tests/test_billing.py).

Formula (per the spec):
    line_total = quantity * unit_price
    grand_total = sum(line_total for every product) + gst_amount

When a tracked object leaves the cart, its DetectedProduct row's quantity
is decremented (or the row is marked not in_cart if quantity hits zero),
and the bill is recalculated -- so removing a "Milk" packet automatically
drops the total exactly as described in the spec's worked example.
"""
from datetime import datetime
from typing import Optional

from app.extensions import db
from app.models import Bill, BillItem, DetectedProduct, Product
from app.utils.logger import get_logger

logger = get_logger(__name__)

GST_RATE = 0.0  # placeholder rate; wire up real tax slabs per product/category later


def get_or_create_bill(session_id: int) -> Bill:
    bill = Bill.query.filter_by(session_id=session_id).first()
    if bill is None:
        bill = Bill(session_id=session_id)
        db.session.add(bill)
        db.session.commit()
    return bill


def register_detection(session_id: int, tracking_id: int, product: Product, confidence: float) -> DetectedProduct:
    """
    Called by the vision pipeline whenever the tracker reports a *new*
    physical object settling in the cart (i.e. a tracking_id not seen
    before, or one that had previously left and has now returned).
    """
    entry = DetectedProduct.query.filter_by(
        session_id=session_id, tracking_id=tracking_id
    ).first()

    if entry is None:
        entry = DetectedProduct(
            session_id=session_id,
            tracking_id=tracking_id,
            product_id=product.id,
            quantity=1,
            confidence=confidence,
            is_in_cart=True,
        )
        db.session.add(entry)
    else:
        # Object re-entered the cart after leaving -> quantity goes back up.
        if not entry.is_in_cart:
            entry.quantity += 1
        entry.is_in_cart = True
        entry.confidence = confidence
        entry.updated_time = datetime.utcnow()

    db.session.commit()
    recalculate_bill(session_id)
    return entry


def mark_object_left_cart(session_id: int, tracking_id: int) -> Optional[DetectedProduct]:
    """Called when the tracker reports a tracking_id has disappeared for
    longer than the configured grace period -- the item left the cart."""
    entry = DetectedProduct.query.filter_by(
        session_id=session_id, tracking_id=tracking_id, is_in_cart=True
    ).first()

    if entry is None:
        return None

    entry.is_in_cart = False
    entry.quantity = max(0, entry.quantity - 1)
    entry.updated_time = datetime.utcnow()
    db.session.commit()
    recalculate_bill(session_id)
    return entry


def recalculate_bill(session_id: int) -> Bill:
    """Recompute total_quantity, unique product count, subtotal and grand
    total for a session from scratch. Simpler and less error-prone than
    incrementally patching totals, and cheap enough to run on every event."""
    bill = get_or_create_bill(session_id)

    active_entries = DetectedProduct.query.filter_by(
        session_id=session_id, is_in_cart=True
    ).filter(DetectedProduct.quantity > 0).all()

    # Aggregate by product so BillItem rows are one-per-product, not one-per-track.
    product_totals = {}
    for entry in active_entries:
        product_totals.setdefault(entry.product_id, 0)
        product_totals[entry.product_id] += entry.quantity

    # Rebuild bill items.
    BillItem.query.filter_by(bill_id=bill.id).delete()

    subtotal = 0.0
    total_quantity = 0
    for product_id, quantity in product_totals.items():
        product = Product.query.get(product_id)
        if product is None:
            continue
        line_total = round(quantity * product.selling_price, 2)
        subtotal += line_total
        total_quantity += quantity
        db.session.add(
            BillItem(
                bill_id=bill.id,
                product_id=product_id,
                quantity=quantity,
                unit_price=product.selling_price,
                total_price=line_total,
            )
        )

    gst_amount = round(subtotal * GST_RATE, 2)

    bill.total_quantity = total_quantity
    bill.total_unique_products = len(product_totals)
    bill.subtotal = round(subtotal, 2)
    bill.gst_amount = gst_amount
    bill.grand_total = round(subtotal + gst_amount, 2)

    db.session.commit()
    return bill


def finalize_bill(session_id: int) -> Bill:
    bill = get_or_create_bill(session_id)
    bill.is_finalized = True
    bill.finalized_at = datetime.utcnow()
    db.session.commit()
    return bill
