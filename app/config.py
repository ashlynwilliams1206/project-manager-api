import os


class Config:
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    DEBUG = False
    TESTING = False
    default_database_uri = None

    def __init__(self):
        self.SQLALCHEMY_DATABASE_URI = (
            os.getenv("DATABASE_URL") or self.default_database_uri
        )
        self.JWT_SECRET = os.getenv("JWT_SECRET")
        self.JWT_LIFETIME_SECONDS = int(
            os.getenv("JWT_LIFETIME_SECONDS", "3600")
        )

        if not self.SQLALCHEMY_DATABASE_URI:
            raise ValueError("DATABASE_URL is required")

        if not self.JWT_SECRET:
            raise ValueError("JWT_SECRET is required")

        if self.JWT_LIFETIME_SECONDS <= 0:
            raise ValueError("JWT_LIFETIME_SECONDS must be positive")


class DevelopmentConfig(Config):
    DEBUG = True
    default_database_uri = "sqlite:///dev.db"


class TestingConfig(Config):
    TESTING = True


class ProductionConfig(Config):
    pass