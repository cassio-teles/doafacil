import os
from pathlib import Path
from flask import Flask, jsonify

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
    Path(app.instance_path).mkdir(parents=True, exist_ok=True)

    @app.get("/health")
    def health():
        return jsonify(status="ok")

    return app
