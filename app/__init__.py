"""Flask application factory."""

import os

from flask import Flask

from app.database import close_db, init_db


def create_app(project_config):
    app = Flask(
        __name__,
        instance_relative_config=True,
        template_folder=os.path.join(
            os.path.dirname(os.path.dirname(__file__)), "templates"
        ),
        static_folder=os.path.join(
            os.path.dirname(os.path.dirname(__file__)), "static"
        ),
    )

    app.config["SECRET_KEY"] = project_config["app"]["secret_key"]
    app.config["PROJECT"] = project_config
    app.config["DEBUG"] = project_config["app"]["debug"]
    app.config["WTF_CSRF_ENABLED"] = True
    app.config["WTF_CSRF_TIME_LIMIT"] = None

    from flask_wtf.csrf import CSRFProtect

    CSRFProtect(app)

    os.makedirs(app.instance_path, exist_ok=True)

    with app.app_context():
        init_db(app)

    app.teardown_appcontext(close_db)

    from app.routes.export import export_bp
    from app.routes.shots import shots_bp
    from app.routes.stats import stats_bp

    app.register_blueprint(shots_bp)
    app.register_blueprint(stats_bp)
    app.register_blueprint(export_bp)

    @app.context_processor
    def inject_globals():
        from app.utils.helpers import format_datetime_display, format_deviation

        return {
            "app_name": project_config["app"]["name"],
            "project": project_config,
            "format_datetime": format_datetime_display,
            "format_deviation": format_deviation,
        }

    return app
