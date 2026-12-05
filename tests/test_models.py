"""Testes unitários do RF02/RF03: transição de status e geração de histórico."""
import pytest

from app import db
from app.models import Item, HistoricoVenda, User, STATUS_DISPONIVEL, STATUS_RESERVADO, STATUS_VENDIDO


def test_senha_nunca_fica_em_texto_claro(app):
    with app.app_context():
        user = User(username="teste")
        user.set_password("minhasenha123")
        assert user.password_hash != "minhasenha123"
        assert user.check_password("minhasenha123") is True
        assert user.check_password("senha-errada") is False


def test_item_comeca_disponivel_por_padrao(app):
    with app.app_context():
        item = Item(nome="Bote Teste", preco=1000.0, descricao="desc")
        assert item.status == STATUS_DISPONIVEL


def test_transicao_disponivel_para_reservado_e_valida(app):
    with app.app_context():
        item = Item(nome="Bote Teste", preco=1000.0, descricao="desc")
        item.atualizar_status(STATUS_RESERVADO)
        assert item.status == STATUS_RESERVADO


def test_transicao_para_vendido_gera_historico(app):
    with app.app_context():
        item = Item(nome="Bote Teste", preco=1500.0, descricao="desc")
        db.session.add(item)
        db.session.commit()

        item.atualizar_status(STATUS_VENDIDO)
        db.session.commit()

        historico = HistoricoVenda.query.filter_by(item_id=item.id).first()
        assert historico is not None
        assert historico.nome_item == "Bote Teste"
        assert historico.preco_venda == 1500.0
        assert item.data_venda is not None


def test_transicao_invalida_de_vendido_para_disponivel_é_bloqueada(app):
    with app.app_context():
        item = Item(nome="Bote Teste", preco=1000.0, descricao="desc")
        item.status = STATUS_VENDIDO

        with pytest.raises(ValueError):
            item.atualizar_status(STATUS_DISPONIVEL)
