from datetime import date
from decimal import Decimal, InvalidOperation
from sqlalchemy import select, update
from app.models import Beneficiario, Produto, LoteDoacao, Distribuicao, ItemDistribuicao, Usuario

def situacao(lote, hoje):
    if lote.data_validade and lote.data_validade < hoje:
        return "Vencido — não distribuir"
    if lote.quantidade_disponivel <= 0:
        return "Sem estoque"
    if lote.data_validade and (lote.data_validade - hoje).days <= 7:
        return "Próximo ao vencimento"
    return "Disponível"

def distribuir(session, familia, lote_id, quantidade, usuario, hoje=None):
    hoje = hoje or date.today()
    try:
        qtd = Decimal(str(quantidade))
        if not qtd.is_finite() or qtd <= 0 or qtd > Decimal("999999999") or qtd.as_tuple().exponent < -3:
            raise ValueError("Informe uma quantidade positiva com até três casas decimais.")
    except (InvalidOperation, TypeError):
        raise ValueError("Quantidade inválida.")
    beneficiario = session.get(Beneficiario, familia)
    autor = session.get(Usuario, usuario)
    lote = session.get(LoteDoacao, lote_id)
    if not beneficiario or not beneficiario.ativo or not autor or not autor.ativo or not lote:
        raise ValueError("Família, usuário ou lote inválido.")
    produto = session.get(Produto, lote.id_produto)
    if not produto.ativo or (produto.controla_validade and not lote.data_validade):
        raise ValueError("Produto indisponível ou sem validade obrigatória.")
    if lote.data_validade and lote.data_validade < hoje:
        raise ValueError("Não é permitido distribuir alimentos vencidos.")
    result = session.execute(update(LoteDoacao).where(LoteDoacao.id_lote == lote_id, LoteDoacao.quantidade_disponivel >= qtd).values(quantidade_disponivel=LoteDoacao.quantidade_disponivel-qtd))
    if result.rowcount != 1:
        raise ValueError("Quantidade superior ao estoque disponível.")
    entrega = Distribuicao(id_beneficiario=familia, id_usuario=usuario, status="concluida")
    session.add(entrega)
    session.flush()
    peso = qtd if produto.unidade_medida == "kg" else (qtd*lote.peso_unitario_kg if lote.peso_unitario_kg else None)
    session.add(ItemDistribuicao(id_distribuicao=entrega.id_distribuicao, id_lote=lote_id, quantidade_distribuida=qtd, peso_distribuido_kg=peso))
    return entrega.id_distribuicao
