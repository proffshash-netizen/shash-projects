# ---- Web framework ----
Flask==3.0.3
Flask-SQLAlchemy==3.1.1
Flask-Login==0.6.3
Flask-WTF==1.2.1
python-dotenv==1.0.1
Werkzeug==3.0.3

# ---- Database ----
SQLAlchemy==2.0.30

# ---- Computer Vision ----
ultralytics==8.2.31        # YOLOv8 (also ships YOLO11 checkpoints)
opencv-python==4.10.0.84
numpy==1.26.4
Pillow==10.3.0

# ---- OCR ----
pytesseract==0.3.10
# NOTE: the Tesseract-OCR binary must also be installed on the OS, e.g.
#   Ubuntu/Debian: sudo apt-get install tesseract-ocr
#   macOS:         brew install tesseract
#   Windows:       https://github.com/UB-Mannheim/tesseract/wiki

# ---- PDF invoices ----
reportlab==4.2.0
qrcode==7.4.2

# ---- Utilities ----
python-dateutil==2.9.0.post0

# ---- Testing ----
pytest==8.2.2
pytest-cov==5.0.0
gunicorn==22.0.0
