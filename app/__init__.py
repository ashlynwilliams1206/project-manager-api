from flask import Flask
from dotenv import load_dotenv

from .auth.routes import auth_bp
from .extensions import db, migrate
from .main.routes import main_bp
from .config import DevelopmentConfig, TestingConfig, ProductionConfig


def create_app(config_name):
    load_dotenv()

    app = Flask(__name__, instance_relative_config=True)

    configs = {
        "development": DevelopmentConfig,
        "testing": TestingConfig,
        "production": ProductionConfig,
    }

    app.config.from_object(configs[config_name]())

    db.init_app(app)

    from app import models

    migrate.init_app(app, db)

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)

    return app