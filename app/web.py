from datetime import date
from flask import Blueprint, render_template, request, redirect, url_for, flash, session as web_session, current_app
from sqlalchemy import select
from sqlalchemy.orm import Session
from argon2 import PasswordHasher
from argon2.exceptions import VerificationError
from functools import wraps
from app.models import Usuario, Produto, LoteDoacao, Beneficiario, Distribuicao, ItemDistribuicao
from app.services import distribuir, situacao

bp = Blueprint("web", __name__)

def db():
    return Session(current_app.extensions["doafacil_engine"])

def protected(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        with db() as s:
            user = s.get(Usuario, web_session.get("uid")) if web_session.get("uid") else None
            if not user or not user.ativo:
                return redirect(url_for("web.login"))
        return fn(*args, **kwargs)
    return wrapper

@bp.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        with db() as s:
            user = s.scalar(select(Usuario).where(Usuario.email == request.form.get("email","").strip().lower()))
            try:
                if user and user.ativo and PasswordHasher().verify(user.senha_hash,request.form.get("senha","")):
                    web_session.clear()
                    web_session["uid"] = user.id_usuario
                    web_session.permanent = True
                    return redirect(url_for("web.home"))
            except VerificationError:
                pass
        flash("Credenciais inválidas.")
    return render_template("login.html")

@bp.post("/sair")
def sair():
    web_session.clear()
    return redirect(url_for("web.login"))

@bp.get("/")
@protected
def home():
    return render_template("home.html")

@bp.get("/estoque")
@protected
def estoque():
    with db() as s:
        busca = request.args.get("busca", "").strip()[:120]
        consulta = select(LoteDoacao, Produto).join(Produto).order_by(Produto.nome, LoteDoacao.id_lote)
        if busca:
            consulta = consulta.where(Produto.nome.icontains(busca, autoescape=True))
        rows = s.execute(consulta).all()
        dados = [(l,p,situacao(l,date.today())) for l,p in rows]
        return render_template("estoque.html", dados=dados, busca=busca)

@bp.route("/distribuicoes/nova",methods=["GET","POST"])
@protected
def nova():
    with db() as s:
        if request.method == "POST":
            try:
                distribuir(s,int(request.form["familia"]),int(request.form["lote"]),request.form["quantidade"],web_session["uid"])
                s.commit()
                flash("Distribuição registrada com sucesso! Estoque atualizado.")
                return redirect(url_for("web.estoque"))
            except (ValueError, KeyError):
                s.rollback()
                flash("Não foi possível registrar a distribuição. Confira a família, a validade e a quantidade disponível.")
        familias=s.scalars(select(Beneficiario).where(Beneficiario.ativo.is_(True))).all()
        lotes=s.execute(select(LoteDoacao,Produto).join(Produto)).all()
        return render_template("nova.html",familias=familias,lotes=lotes)

@bp.get("/historico")
@protected
def historico():
    with db() as s:
        dados=s.execute(select(Distribuicao,Beneficiario,ItemDistribuicao,Produto).join(Beneficiario,Distribuicao.id_beneficiario==Beneficiario.id_beneficiario).join(ItemDistribuicao,Distribuicao.id_distribuicao==ItemDistribuicao.id_distribuicao).join(LoteDoacao,ItemDistribuicao.id_lote==LoteDoacao.id_lote).join(Produto,LoteDoacao.id_produto==Produto.id_produto).order_by(Distribuicao.id_distribuicao.desc())).all()
        return render_template("historico.html",dados=dados)
