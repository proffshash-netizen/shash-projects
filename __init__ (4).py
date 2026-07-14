"""CameraLogs table -- audit trail of camera start/stop/error events."""
from datetime import datetime
from app.extensions import db


class CameraLog(db.Model):
    __tablename__ = "camera_logs"

    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(
        db.Integer, db.ForeignKey("shopping_sessions.id"), nullable=True, index=True
    )
    event_type = db.Column(db.String(40), nullable=False, index=True)  # started|stopped|error|frame_error
    message = db.Column(db.String(255), nullable=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, nullable=False, index=True)

    session = db.relationship("ShoppingSession", back_populates="camera_logs")

    def __repr__(self):
        return f"<CameraLog {self.event_type} @ {self.timestamp}>"
