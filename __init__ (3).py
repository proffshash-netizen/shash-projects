"""
Central place for Flask extension instances so they can be imported
without triggering circular imports between app/__init__.py and the
models/routes packages.
"""
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = "main.landing"
