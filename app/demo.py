from datetime import date, timedelta
from decimal import Decimal
from argon2 import PasswordHasher
from sqlalchemy import select
from app.models import Usuario, Produto, LoteDoacao, Beneficiario

def seed_demo(session, password):
    if session.scalar(select(Usuario.id_usuario).limit(1)):
        return
    hoje = date.today()
    user = Usuario(nome="Coordenador de demonstração", email="demo@doafacil.local", senha_hash=PasswordHasher().hash(password), perfil="coordenador")
    session.add(user)
    session.flush()
    session.add(Beneficiario(nome_responsavel="Família 001", quantidade_integrantes=4))
    for nome, qtd, dias in [("Arroz",20,17),("Feijão",12,3),("Macarrão",8,-2)]:
        produto = Produto(nome=nome,categoria="Alimentos",unidade_medida="kg",controla_validade=True)
        session.add(produto)
        session.flush()
        session.add(LoteDoacao(id_produto=produto.id_produto,id_usuario=user.id_usuario,quantidade_recebida=Decimal(qtd),quantidade_disponivel=Decimal(qtd),data_recebimento=hoje-timedelta(days=5),data_validade=hoje+timedelta(days=dias),origem_doacao="Demonstração"))
