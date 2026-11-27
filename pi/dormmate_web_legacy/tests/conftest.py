import os
import secrets
from pathlib import Path

import pytest
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session

from alembic import command
from app.core.config import get_settings
from app.db import get_db
from app.main import app
from app.storage import LocalMeterImageStorage, get_meter_image_storage


@pytest.fixture(autouse=True)
def settings(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://unused:unused@localhost/unused")
    monkeypatch.setenv("JWT_SECRET_KEY", secrets.token_urlsafe(48))
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def migrated_engine(monkeypatch):
    url = os.getenv("TEST_DATABASE_URL")
    if not url:
        pytest.skip(
            "Set TEST_DATABASE_URL to a dedicated empty PostgreSQL database ending in _test"
        )
    if not (make_url(url).database or "").endswith("_test"):
        pytest.fail("TEST_DATABASE_URL database name must end in _test; migrations are destructive")
    monkeypatch.setenv("DATABASE_URL", url)
    get_settings.cache_clear()
    cfg = Config(str(Path(__file__).resolve().parents[1] / "alembic.ini"))
    engine = create_engine(url)
    command.upgrade(cfg, "head")
    try:
        command.check(cfg)
        yield engine, cfg
    finally:
        engine.dispose()
        command.downgrade(cfg, "base")


@pytest.fixture
def db(migrated_engine):
    engine, _ = migrated_engine
    with engine.connect() as connection:
        transaction = connection.begin()
        with Session(bind=connection, join_transaction_mode="create_savepoint") as session:
            app.dependency_overrides[get_db] = lambda: session
            try:
                yield session
            finally:
                app.dependency_overrides.clear()
        transaction.rollback()


@pytest.fixture
def image_storage(tmp_path):
    storage = LocalMeterImageStorage(root=tmp_path / "meter-images", max_upload_bytes=1024)
    app.dependency_overrides[get_meter_image_storage] = lambda: storage
    try:
        yield storage
    finally:
        app.dependency_overrides.pop(get_meter_image_storage, None)
