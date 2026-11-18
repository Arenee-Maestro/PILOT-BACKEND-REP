from flask import Flask

from life_routines.extensions import db, migrate

from life_routines.routes import lr_pilot_bp

from life_routines.config import (
    Base_Config,
    DevelopmentConfig,
    TestingConfig,
    ProductionConfig,
)

def create_app(config_name):
    app = Flask(__name__)

    config_map = {
        "development": DevelopmentConfig,
        "testing": TestingConfig,
        "production": ProductionConfig,
    }

    config_class = config_map.get(config_name, Base_Config)
    app.config.from_object(config_class)

    db.init_app(app)

    from life_routines import models

    migrate.init_app(app, db)

    app.register_blueprint(lr_pilot_bp)

    return app
