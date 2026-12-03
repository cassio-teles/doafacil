import tempfile
import unittest
from pathlib import Path
from app import create_app
from app.database import create_database
from sqlalchemy import inspect, text

class FoundationTests(unittest.TestCase):
    def test_health(self):
        app = create_app({"TESTING": True})
        response = app.test_client().get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json, {"status": "ok"})

    def test_database_schema(self):
        with tempfile.TemporaryDirectory() as folder:
            engine = create_database(Path(folder) / "test.sqlite3")
            try:
                self.assertEqual(set(inspect(engine).get_table_names()), {
                    "usuarios", "produtos", "lotes_doacoes", "beneficiarios",
                    "distribuicoes", "itens_distribuicao"
                })
                with engine.connect() as connection:
                    self.assertEqual(connection.execute(text("PRAGMA foreign_keys")).scalar(), 1)
            finally:
                engine.dispose()
