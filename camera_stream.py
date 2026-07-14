"""Users table -- shoppers who use the smart cart."""
from datetime import datetime
from flask_login import UserMixin
from app.extensions import db
from app.models.mixins import TimestampMixin


class User(db.Model, UserMixin, TimestampMixin):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False, index=True)
    mobile_number = db.Column(db.String(20), nullable=True, index=True)
    is_admin = db.Column(db.Boolean, default=False, nullable=False)

    sessions = db.relationship(
        "ShoppingSession", back_populates="user", cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<User id={self.id} name={self.name!r}>"

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "mobile_number": self.mobile_number,
            "created_at": self.created_at.isoformat(),
        }
