import os
import tempfile
import pytest

from app import create_app
from app.extensions import db
from app.models.user import User


class TestConfig:
    TESTING = True
    WTF_CSRF_ENABLED = False
    SECRET_KEY = "test-secret"
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    db_fd, db_path = tempfile.mkstemp()
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{db_path}"


@pytest.fixture
def app():
    app = create_app(TestConfig)

    with app.app_context():
        db.create_all()

        admin = User(
            name="Administrador Teste",
            email="admin@test.com",
            role="admin",
            active=True
        )
        admin.set_password("123456")

        viewer = User(
            name="Visualizador Teste",
            email="viewer@test.com",
            role="visualizador",
            active=True
        )
        viewer.set_password("123456")

        db.session.add(admin)
        db.session.add(viewer)
        db.session.commit()

        yield app

        db.session.remove()
        db.drop_all()

    try:
        os.close(TestConfig.db_fd)
    except OSError:
        pass

    try:
        os.unlink(TestConfig.db_path)
    except OSError:
        pass


@pytest.fixture
def client(app):
    return app.test_client()