"""
Seed script -- populates a fresh database with a sample product catalogue
so the demo works out of the box against YOLOv8's COCO-pretrained classes
(banana, apple, orange, bottle, cup, etc.) plus a few illustrative grocery
items for a custom-trained model.

Run with:  python -m app.database.seed
"""
from app import create_app
from app.extensions import db
from app.models import Product

SAMPLE_PRODUCTS = [
    # detection_label matches a COCO class so the demo works with the
    # stock yolov8n.pt checkpoint out of the box.
    dict(product_name="Banana (per unit)", detection_label="banana", mrp=15, selling_price=12, category="Fruits", brand="Farm Fresh", stock=100),
    dict(product_name="Apple (per unit)", detection_label="apple", mrp=35, selling_price=30, category="Fruits", brand="Farm Fresh", stock=100),
    dict(product_name="Orange (per unit)", detection_label="orange", mrp=25, selling_price=20, category="Fruits", brand="Farm Fresh", stock=100),
    dict(product_name="Mineral Water Bottle 1L", detection_label="bottle", mrp=25, selling_price=20, category="Beverages", brand="AquaPure", stock=200),
    dict(product_name="Ceramic Cup / Mug", detection_label="cup", mrp=99, selling_price=79, category="Home", brand="Generic", stock=50),
    dict(product_name="Sandwich / Bakery Pack", detection_label="sandwich", mrp=60, selling_price=55, category="Bakery", brand="Generic", stock=40),
    dict(product_name="Carrot (per unit)", detection_label="carrot", mrp=8, selling_price=6, category="Vegetables", brand="Farm Fresh", stock=150),
    dict(product_name="Broccoli (per unit)", detection_label="broccoli", mrp=45, selling_price=40, category="Vegetables", brand="Farm Fresh", stock=80),
    dict(product_name="Donut Pack", detection_label="donut", mrp=90, selling_price=80, category="Bakery", brand="Generic", stock=30),
    dict(product_name="Toy / Misc Item", detection_label="teddy bear", mrp=299, selling_price=249, category="Misc", brand="Generic", stock=15),
    # Custom grocery labels for when a fine-tuned model is plugged in:
    dict(product_name="Milk Packet 500ml", detection_label="milk_packet", mrp=45, selling_price=40, category="Dairy", brand="DairyBest", stock=100),
    dict(product_name="Bread Loaf", detection_label="bread_loaf", mrp=45, selling_price=42, category="Bakery", brand="BakeHouse", stock=60),
]


def run():
    app = create_app()
    with app.app_context():
        db.create_all()
        created = 0
        for entry in SAMPLE_PRODUCTS:
            if not Product.query.filter_by(detection_label=entry["detection_label"]).first():
                db.session.add(Product(**entry))
                created += 1
        db.session.commit()
        print(f"Seed complete. {created} new products added "
              f"({Product.query.count()} total in catalogue).")


if __name__ == "__main__":
    run()
