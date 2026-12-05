# MouraFibra Gestão

MVP de gestão de inventário e vendas para a **MouraFibra Unipessoal Lda**,
empresa de reparação e comercialização de barcos/iates em Quarteira, Algarve.

Projeto desenvolvido na disciplina de **Projeto de Software** (curso de
Análise e Desenvolvimento de Sistemas), usando a MouraFibra como parceiro
comunitário diagnosticado, alinhado ao **ODS 8 — Trabalho Decente e
Crescimento Econômico** (Meta 8.2: produtividade de pequenos negócios).

## Problema

A gestão de itens em reparo/venda (barcos, motores, peças) era feita de forma
informal (papel, memória, conversas de WhatsApp), causando perda de controlo
sobre o que está disponível, reservado ou já vendido, e nenhum histórico
estruturado de vendas.

## Objetivo do MVP

Permitir que o gestor:
- Cadastre itens (nome, categoria, preço, descrição);
- Controle o status de cada item (disponível → reservado → vendido),
  respeitando uma máquina de estados que impede transições inválidas;
- Mantenha automaticamente um histórico de vendas ao marcar um item como
  vendido;
- Acesse o sistema de forma autenticada e segura.

## Stack técnica

- **Backend:** Python 3 + Flask (application factory)
- **Banco de dados:** SQLite (desenvolvimento) → PostgreSQL (produção)
- **ORM:** Flask-SQLAlchemy
- **Autenticação:** Flask-Login + hashing de senha (Werkzeug/PBKDF2-SHA256)
- **Formulários/validação:** Flask-WTF + WTForms (proteção CSRF nativa)
- **Templates:** Jinja2 (auto-escaping contra XSS)
- **Testes:** pytest (unitários + integração, cliente de teste do Flask)
- **CI:** GitHub Actions (execução automática dos testes a cada push/PR)

## Arquitetura

Monolito MVC em camadas:
- **Model** (`app/models.py`): entidades `User`, `Item`, `HistoricoVenda` e a
  lógica da máquina de estados de status.
- **Controller** (`app/routes.py`): rotas Flask (Blueprint `main_bp`).
- **View** (`app/templates/`): templates Jinja2.

## Segurança (OWASP)

- Senhas nunca em texto puro (hash PBKDF2-SHA256).
- Consultas parametrizadas via SQLAlchemy ORM (sem SQL injection).
- Auto-escaping do Jinja2 contra XSS.
- `login_required` em todas as rotas sensíveis (controle de acesso).
- Mensagens de erro genéricas (sem vazar detalhes internos).
- Segredos (SECRET_KEY, DATABASE_URL) via variáveis de ambiente.

## Como executar localmente

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 seed.py      # cria o usuário inicial "oziel" / senha "mudar123"
python3 wsgi.py
```

Acesse `http://localhost:5000`.

## Como executar os testes

```bash
pytest -v
```

## Estrutura do projeto

```
mourafibra-gestao/
├── app/
│   ├── __init__.py      # application factory
│   ├── models.py        # User, Item, HistoricoVenda
│   ├── forms.py         # LoginForm, ItemForm
│   ├── routes.py        # rotas (Blueprint main_bp)
│   └── templates/       # login.html, listagem.html, cadastro.html, base.html
├── tests/
│   ├── conftest.py
│   ├── test_models.py
│   └── test_routes.py
├── .github/workflows/ci.yml
├── wsgi.py
├── seed.py
└── requirements.txt
```

## Status do projeto

🚧 Em desenvolvimento ativo — Experiência Prática 3 (execução e evidências).
