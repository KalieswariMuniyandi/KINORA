
from flask import Flask

from config import Config
from app.extensions import db, csrf, mail, limiter, migrate

from app.routes.main import main_bp
from app.routes.auth import auth_bp
from app.routes.family import family_bp
from app.routes.members import members_bp
from app.routes.documents import documents_bp
from app.routes.admin import admin_bp

from app import models


def create_app():

    app = Flask(
        __name__,
        instance_relative_config=True
    )

    app.config.from_object(Config)

    db.init_app(app)
    migrate.init_app(app, db)
    csrf.init_app(app)
    mail.init_app(app)
    limiter.init_app(app)

    # Register application blueprints
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(family_bp)
    app.register_blueprint(members_bp)
    app.register_blueprint(documents_bp)
    app.register_blueprint(admin_bp)

    @app.after_request
    def add_security_headers(response):

        response.headers["X-Content-Type-Options"] = "nosniff"

        response.headers["X-Frame-Options"] = "DENY"

        response.headers["Referrer-Policy"] = (
            "strict-origin-when-cross-origin"
        )

        response.headers["Permissions-Policy"] = (
            "camera=(), microphone=(), geolocation=()"
        )

        return response

    return app
