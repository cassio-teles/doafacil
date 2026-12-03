import tempfile
import unittest
from pathlib import Path
from sqlalchemy.orm import Session
from app import create_app
from app.demo import seed_demo
from app.models import LoteDoacao
from app.services import distribuir

class DistributionTests(unittest.TestCase):
    def setUp(self):
        self.folder=tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.app=create_app({"TESTING":True,"SECRET_KEY":"test-only","WTF_CSRF_ENABLED":False,"DATABASE_PATH":str(Path(self.folder.name)/"test.sqlite3")})
        self.engine=self.app.extensions["doafacil_engine"]
        self.addCleanup(self.engine.dispose)
        with Session(self.engine) as s:
            seed_demo(s,"senha-teste-longa-123")
            s.commit()

    def test_distribution(self):
        client=self.app.test_client()
        self.assertEqual(client.get("/estoque").status_code,302)
        client.post("/login",data={"email":"demo@doafacil.local","senha":"senha-teste-longa-123"})
        response=client.post("/distribuicoes/nova",data={"familia":1,"lote":1,"quantidade":5},follow_redirects=True)
        self.assertIn("Estoque atualizado",response.get_data(as_text=True))
        with Session(self.engine) as s:
            self.assertEqual(s.get(LoteDoacao,1).quantidade_disponivel,15)
        self.assertIn("Família 001",client.get("/historico").get_data(as_text=True))

    def test_invalid_distribution(self):
        with Session(self.engine) as s:
            for lote,qtd in [(3,1),(1,21),(1,0)]:
                with self.assertRaises(ValueError):
                    distribuir(s,1,lote,qtd,1)
                s.rollback()
            self.assertEqual(s.get(LoteDoacao,1).quantidade_disponivel,20)

    def test_stock_search(self):
        client = self.app.test_client()
        client.post("/login", data={"email": "demo@doafacil.local", "senha": "senha-teste-longa-123"})
        response = client.get("/estoque", query_string={"busca": "ARRO"})
        self.assertEqual(response.status_code, 200)
        html = response.get_data(as_text=True)
        self.assertIn("Arroz", html)
        self.assertIn("1 lote(s) encontrado(s).", html)
        self.assertNotIn("<td>Feijão</td>", html)
        empty = client.get("/estoque", query_string={"busca": "%"}).get_data(as_text=True)
        self.assertIn("Nenhum alimento encontrado", empty)
        self.assertIn("0 lote(s) encontrado(s).", empty)
        all_rows = client.get("/estoque").get_data(as_text=True)
        self.assertIn("3 lote(s) encontrado(s).", all_rows)
