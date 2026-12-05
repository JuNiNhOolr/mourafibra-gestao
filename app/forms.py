from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SelectField, FloatField, TextAreaField
from wtforms.validators import DataRequired, NumberRange, Length


class LoginForm(FlaskForm):
    username = StringField("Usuário", validators=[DataRequired()])
    password = PasswordField("Senha", validators=[DataRequired()])


class ItemForm(FlaskForm):
    nome = StringField("Nome do item", validators=[DataRequired(), Length(max=150)])
    categoria = SelectField(
        "Categoria",
        choices=[("barco", "Barco"), ("motor", "Motor"), ("acessorio", "Acessório")],
        validators=[DataRequired()],
    )
    preco = FloatField(
        "Preço (€)",
        validators=[DataRequired(message="O campo Preço é obrigatório."),
                    NumberRange(min=0.01, message="O preço deve ser maior que zero.")],
    )
    descricao = TextAreaField("Descrição", validators=[DataRequired()])
