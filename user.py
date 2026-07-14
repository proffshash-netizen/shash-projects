"""SystemLogs table -- generic application-level event log (DB mirror of app/logs/app.log)."""
from datetime import datetime
from app.extensions import db


class SystemLog(db.Model):
    __tablename__ = "system_logs"

    id = db.Column(db.Integer, primary_key=True)
    level = db.Column(db.String(20), nullable=False, index=True)  # INFO|WARNING|ERROR
    source = db.Column(db.String(80), nullable=False, index=True)
    message = db.Column(db.String(500), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, nullable=False, index=True)

    def __repr__(self):
        return f"<SystemLog {self.level} {self.source} @ {self.timestamp}>"
