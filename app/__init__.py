import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = "main.login"
login_manager.login_message = "Faça login para continuar."


def _seed_usuario_inicial():
    """Garante que exista ao menos um usuário de acesso em um banco novo
    (ex: primeiro boot em produção, onde não há console/SSH disponível no
    plano gratuito para rodar seed.py manualmente). Controlável via
    variáveis de ambiente ADMIN_USERNAME / ADMIN_PASSWORD."""
    from app.models import User

    if User.query.first() is not None:
        return

    username = os.environ.get("ADMIN_USERNAME", "oziel")
    password = os.environ.get("ADMIN_PASSWORD", "mudar123")
    user = User(username=username)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()


def create_app(config_overrides=None):
    app = Flask(__name__)

    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-secret-key-change-me")
    db_path = os.path.join(app.instance_path, "mourafibra.db")
    os.makedirs(app.instance_path, exist_ok=True)
    app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get(
        "DATABASE_URL", f"sqlite:///{db_path}"
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    if config_overrides:
        app.config.update(config_overrides)

    db.init_app(app)
    login_manager.init_app(app)

    from app import models  # noqa: F401

    @login_manager.user_loader
    def load_user(user_id):
        return models.User.query.get(int(user_id))

    from app.routes import main_bp
    app.register_blueprint(main_bp)

    with app.app_context():
        db.create_all()
        if not app.config.get("TESTING"):
            # Em testes, os fixtures (tests/conftest.py) controlam os
            # usuários criados; o auto-seed aqui é só para boot real
            # (dev/produção) e colidiria com o usuário "oziel" de teste.
            _seed_usuario_inicial()

    @app.teardown_appcontext
    def shutdown_session(exception=None):
        # Garante que a sessão do SQLAlchemy seja sempre encerrada ao final
        # da requisição (ou em caso de exceção), evitando conexões presas
        # abertas no pool quando a aplicação roda sob PostgreSQL em produção.
        db.session.remove()

    @app.errorhandler(404)
    def not_found(_error):
        return "Página não encontrada.", 404

    @app.errorhandler(500)
    def internal_error(_error):
        # Mensagem genérica: nunca expõe stack trace ou detalhes internos
        # ao usuário final (mitigação OWASP A05: Security Misconfiguration).
        db.session.rollback()
        return "Ocorreu um erro interno. Tente novamente mais tarde.", 500

    return app
