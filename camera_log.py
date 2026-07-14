"""
Application factory.

Using the factory pattern (create_app) instead of a bare module-level Flask
app keeps configuration swappable (development/testing/production) and
avoids circular imports between extensions, models, and routes.
"""
from flask import Flask
from flask_login import LoginManager

from app.config import get_config
from app.extensions import db, login_manager


def create_app(config_object=None):
    app = Flask(__name__)
    app.config.from_object(config_object or get_config())

    db.init_app(app)
    login_manager.init_app(app)

    # Import models before create_all so metadata is fully registered.
    from app import models  # noqa: F401

    @login_manager.user_loader
    def load_user(user_id):
        from app.models import User
        return User.query.get(int(user_id))

    # --- Blueprints ---------------------------------------------------
    from app.routes.main_routes import main_bp
    from app.routes.dashboard_routes import dashboard_bp
    from app.routes.camera_routes import camera_bp
    from app.routes.admin_routes import admin_bp
    from app.routes.api_routes import api_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(camera_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(api_bp)

    # --- Template helpers ------------------------------------------------
    @app.context_processor
    def inject_globals():
        from datetime import datetime
        return {"now": datetime.utcnow, "shop_name": app.config["SHOP_NAME"]}

    with app.app_context():
        db.create_all()

    return app
