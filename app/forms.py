from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SelectField, FloatField, TextAreaField
from wtforms.validators import DataRequired, NumberRange, Length


def _strip(value):
    """Remove espaços nas extremidades antes da validação (evita que o
    usuário contorne DataRequired enviando só espaços em branco)."""
    return value.strip() if isinstance(value, str) else value


class LoginForm(FlaskForm):
    username = StringField(
        "Usuário", validators=[DataRequired(), Length(max=80)], filters=[_strip]
    )
    password = PasswordField("Senha", validators=[DataRequired(), Length(max=128)])


class ItemForm(FlaskForm):
    nome = StringField(
        "Nome do item",
        validators=[DataRequired(), Length(max=150)],
        filters=[_strip],
    )
    categoria = SelectField(
        "Categoria",
        choices=[("barco", "Barco"), ("motor", "Motor"), ("acessorio", "Acessório")],
        validators=[DataRequired()],
    )
    preco = FloatField(
        "Preço (€)",
        validators=[DataRequired(message="O campo Preço é obrigatório."),
                    NumberRange(min=0.01, max=10_000_000,
                                message="O preço deve estar entre 0,01€ e 10.000.000€.")],
    )
    descricao = TextAreaField(
        "Descrição",
        validators=[DataRequired(), Length(max=2000, message="Máximo de 2000 caracteres.")],
        filters=[_strip],
    )
