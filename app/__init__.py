from flask import Flask, render_template
from config import Config
from app.extensions import db, login_manager, migrate, csrf
from app.content.help_texts import HELP_CONTENT
from app.security.access import has_access, ROLE_LABELS

import getpass
import os


login_manager.login_view = "auth.login"
login_manager.login_message = "Faça login para acessar o sistema."
login_manager.login_message_category = "warning"


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)
    csrf.init_app(app)

    from app.models import user, category, transaction, monthly_closing, financial_goal

    from app.routes.auth import auth_bp
    from app.routes.dashboard import dashboard_bp
    from app.routes.categories import categories_bp
    from app.routes.transactions import transactions_bp
    from app.routes.payables import payables_bp
    from app.routes.receivables import receivables_bp
    from app.routes.cashflow import cashflow_bp
    from app.routes.reports import reports_bp
    from app.routes.goals import goals_bp
    from app.routes.closings import closings_bp
    from app.routes.indicators import indicators_bp
    from app.routes.users import users_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(categories_bp)
    app.register_blueprint(transactions_bp)
    app.register_blueprint(payables_bp)
    app.register_blueprint(receivables_bp)
    app.register_blueprint(cashflow_bp)
    app.register_blueprint(reports_bp)
    app.register_blueprint(goals_bp)
    app.register_blueprint(closings_bp)
    app.register_blueprint(indicators_bp)
    app.register_blueprint(users_bp)

    @app.context_processor
    def inject_globals():
        return {
            "HELP_CONTENT": HELP_CONTENT,
            "can_access": has_access,
            "ROLE_LABELS": ROLE_LABELS
        }

    @app.errorhandler(403)
    def forbidden(error):
        return render_template("errors/403.html"), 403

    @app.errorhandler(404)
    def not_found(error):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return render_template("errors/500.html"), 500

    @app.cli.command("create-admin")
    def create_admin():
        from app.models.user import User

        email = "admin@controlcash.com"
        password = "123456"

        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            print("Usuário administrador já existe.")
            return

        admin = User(
            name="Administrador",
            email=email,
            role="admin",
            active=True
        )
        admin.set_password(password)

        db.session.add(admin)
        db.session.commit()

        print("Usuário administrador criado com sucesso.")
        print(f"Email: {email}")
        print(f"Senha: {password}")

    @app.cli.command("fix-admin-role")
    def fix_admin_role():
        from app.models.user import User

        user = User.query.filter_by(email="admin@controlcash.com").first()
        if not user:
            print("Usuário admin@controlcash.com não encontrado.")
            return

        user.role = "admin"
        user.active = True
        db.session.commit()

        print("Perfil do administrador ajustado com sucesso.")

    @app.cli.command("seed-demo")
    def seed_demo():
        from datetime import date, timedelta
        from decimal import Decimal

        from app.models.user import User
        from app.models.category import Category
        from app.models.transaction import Transaction

        users_data = [
            ("Administrador", "admin@controlcash.com", "admin"),
            ("Financeiro", "financeiro@controlcash.com", "financeiro"),
            ("Analista", "analista@controlcash.com", "analista"),
            ("Operador", "operador@controlcash.com", "operador"),
            ("Visualizador", "visualizador@controlcash.com", "visualizador"),
        ]

        for name, email, role in users_data:
            user = User.query.filter_by(email=email).first()
            if not user:
                user = User(name=name, email=email, role=role, active=True)
                user.set_password("123456")
                db.session.add(user)

        db.session.commit()

        categories_data = [
            ("Vendas", "receita", "#16a34a"),
            ("Serviços", "receita", "#2563eb"),
            ("Aluguel", "despesa", "#dc2626"),
            ("Internet", "despesa", "#d97706"),
            ("Marketing", "despesa", "#7c3aed"),
        ]

        for name, category_type, color in categories_data:
            category = Category.query.filter_by(name=name).first()
            if not category:
                category = Category(
                    name=name,
                    type=category_type,
                    color=color,
                    active=True
                )
                db.session.add(category)

        db.session.commit()

        sales = Category.query.filter_by(name="Vendas").first()
        services = Category.query.filter_by(name="Serviços").first()
        rent = Category.query.filter_by(name="Aluguel").first()
        internet = Category.query.filter_by(name="Internet").first()

        if Transaction.query.count() == 0:
            demo_transactions = [
                Transaction(
                    type="receita",
                    origin="manual",
                    description="Venda de produto",
                    amount=Decimal("1500.00"),
                    launch_date=date.today() - timedelta(days=8),
                    payment_date=date.today() - timedelta(days=8),
                    category_id=sales.id,
                    status="recebido"
                ),
                Transaction(
                    type="receita",
                    origin="conta_receber",
                    description="Serviço mensal",
                    amount=Decimal("900.00"),
                    launch_date=date.today() - timedelta(days=3),
                    due_date=date.today() + timedelta(days=5),
                    category_id=services.id,
                    client_supplier="Cliente XPTO",
                    status="pendente"
                ),
                Transaction(
                    type="despesa",
                    origin="conta_pagar",
                    description="Aluguel escritório",
                    amount=Decimal("1200.00"),
                    launch_date=date.today() - timedelta(days=5),
                    due_date=date.today() + timedelta(days=2),
                    category_id=rent.id,
                    client_supplier="Imobiliária Central",
                    status="pendente"
                ),
                Transaction(
                    type="despesa",
                    origin="manual",
                    description="Plano de internet",
                    amount=Decimal("180.00"),
                    launch_date=date.today() - timedelta(days=1),
                    payment_date=date.today() - timedelta(days=1),
                    category_id=internet.id,
                    status="pago"
                ),
            ]

            db.session.add_all(demo_transactions)
            db.session.commit()

        print("Dados de demonstração criados com sucesso.")

    return app