from flask import Blueprint, jsonify, current_app
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

health_bp = Blueprint("health", __name__)

@health_bp.get("/health")
def health():
    try:
        with current_app.extensions["doafacil_engine"].connect() as connection:
            connection.execute(text("SELECT 1")).scalar()
    except SQLAlchemyError:
        current_app.logger.exception("Falha na verificação do banco de dados")
        return jsonify(status="unavailable"), 503
    return jsonify(status="ok")
