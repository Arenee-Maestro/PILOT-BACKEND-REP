import os


class Base_Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "super-secret-key")

    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "secret-super-jwt-key")

    JWT_LIFETIME_MINUTES = 60

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        "sqlite:////dev.db"
    )

class DevelopmentConfig(Base_Config):
    DEBUG = True

class TestingConfig(Base_Config):
    TESTING = True

class ProductionConfig(Base_Config):
    DEBUG = False
