import pytest
from httpx import ASGITransport, AsyncClient

from web_mouse.config import Settings
from web_mouse.database import init_db


@pytest.fixture
def tmp_db(tmp_path):
    db_path = tmp_path / "test.db"
    init_db(db_path)
    return db_path


@pytest.fixture
def app(tmp_path, monkeypatch):
    db_path = tmp_path / "test.db"
    init_db(db_path)
    test_settings = Settings(db_path=db_path)
    monkeypatch.setattr("web_mouse.config.settings", test_settings)
    monkeypatch.setattr("web_mouse.routes.api.settings", test_settings)
    monkeypatch.setattr("web_mouse.routes.pages.settings", test_settings)

    from web_mouse.app import create_app

    return create_app()


@pytest.fixture
async def client(app):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c
