"""ShoppingSessions table -- one row per 'Start Scan' -> 'End Shopping' run."""
from datetime import datetime
from app.extensions import db
from app.models.mixins import TimestampMixin


class ShoppingSession(db.Model, TimestampMixin):
    __tablename__ = "shopping_sessions"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    session_name = db.Column(db.String(120), nullable=False)
    started_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    ended_at = db.Column(db.DateTime, nullable=True)
    status = db.Column(
        db.String(20), default="active", nullable=False, index=True
    )  # active | completed | cancelled

    user = db.relationship("User", back_populates="sessions")
    detected_products = db.relationship(
        "DetectedProduct", back_populates="session", cascade="all, delete-orphan"
    )
    bill = db.relationship(
        "Bill", back_populates="session", uselist=False, cascade="all, delete-orphan"
    )
    camera_logs = db.relationship(
        "CameraLog", back_populates="session", cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<ShoppingSession id={self.id} name={self.session_name!r} status={self.status}>"
