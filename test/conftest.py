import pytest
from app import create_app

@pytest.fixture(scope="session")
def app():
    app = create_app()
    # activa modo testing si quieres
    app.config["TESTING"] = True
    # push de contexto para toda la sesión
    ctx = app.app_context()
    ctx.push()
    yield app
    ctx.pop()

@pytest.fixture()
def client(app):
    return app.test_client()
