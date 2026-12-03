from sqlalchemy import Boolean, CheckConstraint, Date, DateTime, ForeignKey, Numeric, String, UniqueConstraint, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from datetime import date, datetime
from decimal import Decimal

class Base(DeclarativeBase):
    pass

class Usuario(Base):
    __tablename__ = "usuarios"
    id_usuario: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(120))
    email: Mapped[str] = mapped_column(String(254), unique=True)
    senha_hash: Mapped[str] = mapped_column(String(255))
    perfil: Mapped[str] = mapped_column(String(20))
    ativo: Mapped[bool] = mapped_column(Boolean, default=True)
    data_cadastro: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    __table_args__ = (CheckConstraint("perfil IN ('coordenador','voluntario')"),)

class Produto(Base):
    __tablename__ = "produtos"
    id_produto: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(120))
    categoria: Mapped[str] = mapped_column(String(80))
    unidade_medida: Mapped[str] = mapped_column(String(10))
    controla_validade: Mapped[bool] = mapped_column(Boolean, default=True)
    estoque_minimo: Mapped[Decimal | None] = mapped_column(Numeric(12,3))
    ativo: Mapped[bool] = mapped_column(Boolean, default=True)
    __table_args__ = (UniqueConstraint("nome","unidade_medida"), CheckConstraint("unidade_medida IN ('kg','litro','unidade')"), CheckConstraint("estoque_minimo >= 0"))

class LoteDoacao(Base):
    __tablename__ = "lotes_doacoes"
    id_lote: Mapped[int] = mapped_column(primary_key=True)
    id_produto: Mapped[int] = mapped_column(ForeignKey("produtos.id_produto"))
    id_usuario: Mapped[int] = mapped_column(ForeignKey("usuarios.id_usuario"))
    quantidade_recebida: Mapped[Decimal] = mapped_column(Numeric(12,3))
    quantidade_disponivel: Mapped[Decimal] = mapped_column(Numeric(12,3))
    quantidade_descartada: Mapped[Decimal] = mapped_column(Numeric(12,3), default=0)
    peso_unitario_kg: Mapped[Decimal | None] = mapped_column(Numeric(12,3))
    data_recebimento: Mapped[date] = mapped_column(Date)
    data_validade: Mapped[date | None] = mapped_column(Date)
    origem_doacao: Mapped[str | None] = mapped_column(String(120))
    observacoes: Mapped[str | None] = mapped_column(String(500))
    __table_args__ = (CheckConstraint("quantidade_recebida > 0"), CheckConstraint("quantidade_disponivel >= 0 AND quantidade_descartada >= 0"), CheckConstraint("quantidade_disponivel + quantidade_descartada <= quantidade_recebida"), CheckConstraint("peso_unitario_kg > 0"))

class Beneficiario(Base):
    __tablename__ = "beneficiarios"
    id_beneficiario: Mapped[int] = mapped_column(primary_key=True)
    nome_responsavel: Mapped[str] = mapped_column(String(120))
    telefone: Mapped[str | None] = mapped_column(String(25))
    quantidade_integrantes: Mapped[int]
    data_cadastro: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    ativo: Mapped[bool] = mapped_column(Boolean, default=True)
    __table_args__ = (CheckConstraint("quantidade_integrantes > 0"),)

class Distribuicao(Base):
    __tablename__ = "distribuicoes"
    id_distribuicao: Mapped[int] = mapped_column(primary_key=True)
    id_beneficiario: Mapped[int] = mapped_column(ForeignKey("beneficiarios.id_beneficiario"))
    id_usuario: Mapped[int] = mapped_column(ForeignKey("usuarios.id_usuario"))
    data_distribuicao: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    status: Mapped[str] = mapped_column(String(15), default="concluida")
    observacoes: Mapped[str | None] = mapped_column(String(500))
    __table_args__ = (CheckConstraint("status IN ('concluida','cancelada')"),)

class ItemDistribuicao(Base):
    __tablename__ = "itens_distribuicao"
    id_item_distribuicao: Mapped[int] = mapped_column(primary_key=True)
    id_distribuicao: Mapped[int] = mapped_column(ForeignKey("distribuicoes.id_distribuicao"))
    id_lote: Mapped[int] = mapped_column(ForeignKey("lotes_doacoes.id_lote"))
    quantidade_distribuida: Mapped[Decimal] = mapped_column(Numeric(12,3))
    peso_distribuido_kg: Mapped[Decimal | None] = mapped_column(Numeric(12,3))
    __table_args__ = (UniqueConstraint("id_distribuicao","id_lote"), CheckConstraint("quantidade_distribuida > 0"), CheckConstraint("peso_distribuido_kg > 0"))
