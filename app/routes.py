from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_user, logout_user, login_required, current_user

from app import db
from app.models import Item, HistoricoVenda, User, STATUS_VALIDOS
from app.forms import LoginForm, ItemForm

main_bp = Blueprint("main", __name__)


@main_bp.route("/health")
def health():
    """Endpoint de monitoramento pós-lançamento (uptime check): verifica que
    a aplicação está no ar e que a conexão com o banco de dados responde."""
    try:
        db.session.execute(db.text("SELECT 1"))
        return jsonify(status="ok", database="ok"), 200
    except Exception as exc:  # noqa: BLE001
        return jsonify(status="degraded", database="erro", detalhe=str(exc)), 503


@main_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.listagem"))

    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        # RNF01: mensagem de erro genérica, nunca indicando qual campo está incorreto
        if user is None or not user.check_password(form.password.data):
            flash("Usuário ou senha inválidos. Verifique os dados e tente novamente.", "error")
            return render_template("login.html", form=form)

        login_user(user)
        return redirect(url_for("main.listagem"))

    return render_template("login.html", form=form)


@main_bp.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("main.login"))


@main_bp.route("/")
@login_required
def listagem():
    status_filtro = request.args.get("status")
    query = Item.query
    if status_filtro in STATUS_VALIDOS:
        query = query.filter_by(status=status_filtro)
    itens = query.order_by(Item.data_cadastro.desc()).all()
    return render_template("listagem.html", itens=itens, status_filtro=status_filtro)


@main_bp.route("/itens/<int:item_id>/status/<string:novo_status>", methods=["POST"])
@login_required
def atualizar_status(item_id, novo_status):
    item = Item.query.get_or_404(item_id)
    try:
        item.atualizar_status(novo_status)
        db.session.commit()
        flash(f'Status de "{item.nome}" atualizado para {novo_status}.', "success")
    except ValueError as exc:
        db.session.rollback()
        flash(str(exc), "error")
    return redirect(url_for("main.listagem"))


@main_bp.route("/cadastro", methods=["GET", "POST"])
@login_required
def cadastro():
    form = ItemForm()
    if form.validate_on_submit():
        item = Item(
            nome=form.nome.data,
            categoria=form.categoria.data,
            preco=form.preco.data,
            descricao=form.descricao.data,
        )
        db.session.add(item)
        db.session.commit()
        flash(f'Item "{item.nome}" cadastrado com sucesso.', "success")
        return redirect(url_for("main.listagem"))

    historico = HistoricoVenda.query.order_by(HistoricoVenda.data_venda.desc()).all()
    return render_template("cadastro.html", form=form, historico=historico)


@main_bp.route("/itens/<int:item_id>/editar", methods=["GET", "POST"])
@login_required
def editar_item(item_id):
    # RF05 (ajuste pós-validação de usabilidade): permite corrigir dados de
    # um item já cadastrado sem precisar excluir/recriar manualmente no banco.
    item = Item.query.get_or_404(item_id)
    if item.status == "vendido":
        flash("Itens já vendidos não podem ser editados.", "error")
        return redirect(url_for("main.listagem"))

    form = ItemForm(obj=item)
    if form.validate_on_submit():
        item.nome = form.nome.data
        item.categoria = form.categoria.data
        item.preco = form.preco.data
        item.descricao = form.descricao.data
        db.session.commit()
        flash(f'Item "{item.nome}" atualizado com sucesso.', "success")
        return redirect(url_for("main.listagem"))

    return render_template("editar_item.html", form=form, item=item)
