import pytest

from app import create_app, db
from app.models import User, Item


@pytest.fixture
def app():
    app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "WTF_CSRF_ENABLED": False,
    })
    yield app


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def usuario(app):
    with app.app_context():
        user = User(username="oziel")
        user.set_password("senha-teste")
        db.session.add(user)
        db.session.commit()
        return user.id


@pytest.fixture
def login(client, usuario):
    client.post("/login", data={"username": "oziel", "password": "senha-teste"})
    return client
