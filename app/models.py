from datetime import datetime, date

from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

from app import db

STATUS_DISPONIVEL = "disponivel"
STATUS_RESERVADO = "reservado"
STATUS_VENDIDO = "vendido"

STATUS_VALIDOS = [STATUS_DISPONIVEL, STATUS_RESERVADO, STATUS_VENDIDO]

# Transições de status permitidas (RF02 / RNF02)
TRANSICOES_PERMITIDAS = {
    STATUS_DISPONIVEL: {STATUS_RESERVADO, STATUS_VENDIDO},
    STATUS_RESERVADO: {STATUS_DISPONIVEL, STATUS_VENDIDO},
    STATUS_VENDIDO: set(),  # vendido é estado final, não pode ser revertido
}


class User(db.Model, UserMixin):
    __tablename__ = "user"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)

    def set_password(self, password: str) -> None:
        # RNF01: hash robusto (PBKDF2-SHA256 via Werkzeug), nunca texto limpo
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)


class Item(db.Model):
    __tablename__ = "item"

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(150), nullable=False)
    descricao = db.Column(db.Text, nullable=False, default="")
    categoria = db.Column(db.String(50), nullable=False, default="barco")
    preco = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), nullable=False, default=STATUS_DISPONIVEL)
    data_cadastro = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    data_venda = db.Column(db.Date, nullable=True)

    historico = db.relationship(
        "HistoricoVenda", backref="item", uselist=False, cascade="all, delete-orphan"
    )

    def __init__(self, **kwargs):
        kwargs.setdefault("status", STATUS_DISPONIVEL)
        kwargs.setdefault("descricao", "")
        kwargs.setdefault("categoria", "barco")
        super().__init__(**kwargs)

    def pode_transicionar_para(self, novo_status: str) -> bool:
        if novo_status not in STATUS_VALIDOS:
            return False
        return novo_status in TRANSICOES_PERMITIDAS.get(self.status, set())

    def atualizar_status(self, novo_status: str):
        """Aplica a transição de status (RF02), criando o HistoricoVenda (RF03)
        automaticamente quando o item é marcado como vendido."""
        if not self.pode_transicionar_para(novo_status):
            raise ValueError(
                f"Transição inválida: '{self.status}' -> '{novo_status}'"
            )

        self.status = novo_status

        if novo_status == STATUS_VENDIDO:
            self.data_venda = date.today()
            registro = HistoricoVenda(
                item_id=self.id,
                nome_item=self.nome,
                preco_venda=self.preco,
                data_venda=self.data_venda,
            )
            db.session.add(registro)

    def texto_anuncio(self) -> str:
        """RF04 (desejável): gera texto pronto para colar em plataformas externas."""
        return (
            f"{self.nome}\n"
            f"{self.descricao}\n"
            f"Preço: {self.preco:.2f} €\n"
            f"Contato: MouraFibra - Quarteira, Algarve"
        )


class HistoricoVenda(db.Model):
    __tablename__ = "historico_venda"

    id = db.Column(db.Integer, primary_key=True)
    item_id = db.Column(db.Integer, db.ForeignKey("item.id"), nullable=False)
    nome_item = db.Column(db.String(150), nullable=False)
    preco_venda = db.Column(db.Float, nullable=False)
    data_venda = db.Column(db.Date, nullable=False, default=date.today)
