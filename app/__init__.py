import os
from datetime import timedelta
from flask_wtf.csrf import CSRFProtect
from app.database import create_database
from pathlib import Path
from flask import Flask
from app.routes import health_bp

def create_app(config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("DOAFACIL_SECRET_KEY"),
        DATABASE_PATH=os.environ.get("DOAFACIL_DATABASE", str(Path(app.instance_path) / "doafacil.sqlite3")),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=True,
    )
    if config:
        app.config.update(config)
    if not app.testing and not app.config.get("SECRET_KEY"):
        raise RuntimeError("Configure DOAFACIL_SECRET_KEY antes de iniciar a aplicação.")
    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(minutes=30)
    app.config['MAX_CONTENT_LENGTH'] = 65536
    CSRFProtect(app)
    app.extensions['doafacil_engine'] = create_database(app.config['DATABASE_PATH'])
    from app.web import bp
    app.register_blueprint(bp)
    app.register_blueprint(health_bp)

    @app.after_request
    def security_headers(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "no-referrer"
        return response

    return app
