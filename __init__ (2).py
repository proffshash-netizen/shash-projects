"""Product catalogue CRUD used by the Admin Panel."""
import os
import uuid
from typing import Optional

from werkzeug.utils import secure_filename

from app.extensions import db
from app.models import Product
from app.utils.validators import allowed_file
from app.utils.logger import get_logger

logger = get_logger(__name__)


def save_product_image(file_storage, upload_folder: str, allowed_extensions: set) -> Optional[str]:
    if not file_storage or file_storage.filename == "":
        return None
    if not allowed_file(file_storage.filename, allowed_extensions):
        raise ValueError("Unsupported image type.")

    ext = file_storage.filename.rsplit(".", 1)[1].lower()
    filename = f"{uuid.uuid4().hex}.{ext}"
    filename = secure_filename(filename)
    os.makedirs(upload_folder, exist_ok=True)
    full_path = os.path.join(upload_folder, filename)
    file_storage.save(full_path)
    return filename


def create_product(data: dict, image_filename: Optional[str] = None) -> Product:
    product = Product(
        product_name=data["product_name"],
        detection_label=data["detection_label"],
        mrp=float(data["mrp"]),
        selling_price=float(data["selling_price"]),
        category=data.get("category"),
        brand=data.get("brand"),
        image_path=image_filename,
        stock=int(data.get("stock", 0)),
    )
    db.session.add(product)
    db.session.commit()
    return product


def update_product(product: Product, data: dict, image_filename: Optional[str] = None) -> Product:
    product.product_name = data.get("product_name", product.product_name)
    product.detection_label = data.get("detection_label", product.detection_label)
    product.mrp = float(data.get("mrp", product.mrp))
    product.selling_price = float(data.get("selling_price", product.selling_price))
    product.category = data.get("category", product.category)
    product.brand = data.get("brand", product.brand)
    product.stock = int(data.get("stock", product.stock))
    if image_filename:
        product.image_path = image_filename
    db.session.commit()
    return product


def delete_product(product: Product):
    db.session.delete(product)
    db.session.commit()


def search_products(query: str):
    like = f"%{query}%"
    return Product.query.filter(
        db.or_(Product.product_name.ilike(like), Product.brand.ilike(like), Product.category.ilike(like))
    ).all()
