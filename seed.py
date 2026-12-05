"""Cria o usuário gestor inicial. Rode uma única vez: python seed.py"""
from app import create_app, db
from app.models import User

app = create_app()

with app.app_context():
    if User.query.filter_by(username="oziel").first() is None:
        user = User(username="oziel")
        user.set_password("mudar123")  # trocar no primeiro acesso
        db.session.add(user)
        db.session.commit()
        print("Usuário 'oziel' criado com sucesso.")
    else:
        print("Usuário 'oziel' já existe.")
