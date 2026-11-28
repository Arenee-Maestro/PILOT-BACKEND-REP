from flask import Flask, jsonify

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

    from life_routines import models, tasks

    migrate.init_app(app, db)

    app.register_blueprint(lr_pilot_bp)

    @app.errorhandler(404)
    def error_404(err):
        response_body = {
            "error": "not_found",
            "message": "resource not found",
        }
        return jsonify(response_body), 404

    @app.errorhandler(500)
    def error_500(err):
        response_body = {
            "error": "server_error",
            "message": "an unexpected error occurred",
        }
        return jsonify(response_body), 500

    return app
