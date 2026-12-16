from flask import Flask, current_app
from dotenv import load_dotenv
from werkzeug.exceptions import HTTPException

from .auth.routes import auth_bp
from .extensions import db, migrate
from .main.routes import main_bp
from .config import DevelopmentConfig, TestingConfig, ProductionConfig


def handle_http_error(error):
    errors = {
        400: ("validation_error", "Bad request"),
        401: ("unauthorized", "Authentication required"),
        403: ("forbidden", "Access forbidden"),
        404: ("not_found", "Resource not found"),
        405: ("method_not_allowed", "Method not allowed"),
        500: ("internal_server_error", "Internal server error")
    }

    code, message = errors.get(
        error.code,
        ("http_error", error.name)
    )

    response = error.get_response()

    response.set_data(current_app.json.dumps({
        "code": code,
        "message": message,
        "details": {}
    }))

    response.content_type = "application/json"

    return response


def create_app(config_name):
    load_dotenv()

    app = Flask(__name__, instance_relative_config=True)

    configs = {
        "development": DevelopmentConfig,
        "testing": TestingConfig,
        "production": ProductionConfig,
    }

    app.config.from_object(configs[config_name]())
    app.config["PROPAGATE_EXCEPTIONS"] = False

    db.init_app(app)

    from app import models

    migrate.init_app(app, db)

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)

    app.register_error_handler(HTTPException, handle_http_error)

    return app