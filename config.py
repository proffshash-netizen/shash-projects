"""
Receipt service -- generates a PDF invoice for a finalised shopping
session using ReportLab, plus a QR-code placeholder image via `qrcode`.
"""
import io
import os
from datetime import datetime

import qrcode
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image as RLImage,
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

from app.models import Bill, ShoppingSession
from app.utils.logger import get_logger

logger = get_logger(__name__)


def _make_qr_placeholder(bill_id: int) -> io.BytesIO:
    qr = qrcode.QRCode(box_size=4, border=2)
    qr.add_data(f"SMART-GROCERY-CART-BILL-{bill_id}-PLACEHOLDER")
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf


def generate_receipt_pdf(session: ShoppingSession, bill: Bill, shop_name: str, shop_address: str, gst_placeholder: str, output_path: str) -> str:
    """Builds a PDF invoice at `output_path` and returns that path."""
    doc = SimpleDocTemplate(
        output_path, pagesize=A4,
        topMargin=18 * mm, bottomMargin=18 * mm, leftMargin=18 * mm, rightMargin=18 * mm,
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "ShopTitle", parent=styles["Title"], fontSize=20, textColor=colors.HexColor("#1A73E8")
    )
    normal = styles["Normal"]

    elements = []
    elements.append(Paragraph(shop_name, title_style))
    elements.append(Paragraph(shop_address, normal))
    elements.append(Paragraph(gst_placeholder, normal))
    elements.append(Spacer(1, 10 * mm))

    meta_table = Table(
        [
            ["Invoice Date:", datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")],
            ["Customer:", session.user.name],
            ["Shopping Session:", session.session_name],
            ["Session ID:", str(session.id)],
        ],
        colWidths=[45 * mm, 100 * mm],
    )
    meta_table.setStyle(TableStyle([("FONTSIZE", (0, 0), (-1, -1), 10)]))
    elements.append(meta_table)
    elements.append(Spacer(1, 8 * mm))

    data = [["Product", "Quantity", "Unit Price", "Total"]]
    for item in bill.items:
        data.append([
            item.product.product_name,
            str(item.quantity),
            f"Rs. {item.unit_price:.2f}",
            f"Rs. {item.total_price:.2f}",
        ])

    data.append(["", "", "Subtotal", f"Rs. {bill.subtotal:.2f}"])
    data.append(["", "", "GST (placeholder)", f"Rs. {bill.gst_amount:.2f}"])
    data.append(["", "", "Grand Total", f"Rs. {bill.grand_total:.2f}"])

    items_table = Table(data, colWidths=[70 * mm, 30 * mm, 35 * mm, 35 * mm])
    items_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1A73E8")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("GRID", (0, 0), (-1, len(bill.items)), 0.5, colors.HexColor("#DADCE0")),
                ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
                ("FONTNAME", (2, len(data) - 1), (-1, len(data) - 1), "Helvetica-Bold"),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    elements.append(items_table)
    elements.append(Spacer(1, 10 * mm))

    qr_buf = _make_qr_placeholder(bill.id)
    elements.append(RLImage(qr_buf, width=30 * mm, height=30 * mm))
    elements.append(Spacer(1, 4 * mm))
    elements.append(Paragraph("Thank you for shopping with Smart Grocery Cart!", normal))

    doc.build(elements)
    logger.info("Receipt PDF written to %s", output_path)
    return output_path
