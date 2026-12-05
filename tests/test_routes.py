"""Testes de integração: fluxo de login, cadastro e atualização de status via HTTP."""
from app import db
from app.models import Item


def test_rota_protegida_sem_login_redireciona_para_login(client):
    resp = client.get("/", follow_redirects=False)
    assert resp.status_code in (301, 302)
    assert "/login" in resp.headers["Location"]


def test_login_com_credenciais_invalidas_mostra_erro_generico(client, usuario):
    resp = client.post(
        "/login",
        data={"username": "oziel", "password": "senha-errada"},
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert "inválidos" in resp.get_data(as_text=True)


def test_login_com_credenciais_validas_acessa_listagem(client, usuario):
    resp = client.post(
        "/login",
        data={"username": "oziel", "password": "senha-teste"},
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert "Itens" in resp.get_data(as_text=True)


def test_cadastro_de_item_com_sucesso(app, login):
    resp = login.post(
        "/cadastro",
        data={
            "nome": "Motor Yamaha 15C",
            "categoria": "motor",
            "preco": "1200.0",
            "descricao": "Motor usado, revisado",
        },
        follow_redirects=True,
    )
    assert resp.status_code == 200
    with app.app_context():
        item = Item.query.filter_by(nome="Motor Yamaha 15C").first()
        assert item is not None
        assert item.preco == 1200.0


def test_cadastro_sem_preco_exibe_erro_de_validacao(login):
    resp = login.post(
        "/cadastro",
        data={"nome": "Item sem preço", "categoria": "barco", "descricao": "desc"},
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert "obrigatório" in resp.get_data(as_text=True)


def test_atualizar_status_para_vendido_cria_historico(app, login):
    with app.app_context():
        item = Item(nome="Veleiro X", preco=5000.0, descricao="desc")
        db.session.add(item)
        db.session.commit()
        item_id = item.id

    resp = login.post(f"/itens/{item_id}/status/vendido", follow_redirects=True)
    assert resp.status_code == 200

    with app.app_context():
        item = Item.query.get(item_id)
        assert item.status == "vendido"


def test_transicao_invalida_retorna_mensagem_de_erro(app, login):
    with app.app_context():
        item = Item(nome="Item Vendido", preco=2000.0, descricao="desc")
        item.status = "vendido"
        db.session.add(item)
        db.session.commit()
        item_id = item.id

    resp = login.post(f"/itens/{item_id}/status/disponivel", follow_redirects=True)
    assert resp.status_code == 200
    assert "Transição inválida" in resp.get_data(as_text=True)


def test_editar_item_disponivel_atualiza_dados(app, login):
    with app.app_context():
        item = Item(nome="Nome Errado", preco=100.0, descricao="desc")
        db.session.add(item)
        db.session.commit()
        item_id = item.id

    resp = login.post(
        f"/itens/{item_id}/editar",
        data={
            "nome": "Nome Corrigido",
            "categoria": "barco",
            "preco": "150.0",
            "descricao": "descricao corrigida",
        },
        follow_redirects=True,
    )
    assert resp.status_code == 200

    with app.app_context():
        item = Item.query.get(item_id)
        assert item.nome == "Nome Corrigido"
        assert item.preco == 150.0


def test_editar_item_vendido_e_bloqueado(app, login):
    with app.app_context():
        item = Item(nome="Item Vendido", preco=500.0, descricao="desc")
        item.status = "vendido"
        db.session.add(item)
        db.session.commit()
        item_id = item.id

    resp = login.get(f"/itens/{item_id}/editar", follow_redirects=True)
    assert resp.status_code == 200
    assert "não podem ser editados" in resp.get_data(as_text=True)
