from contextlib import nullcontext

import pytest
from sqlalchemy import select

from app import bootstrap
from app.core.security import verify_password
from app.models import User, UserRole

pytestmark = pytest.mark.integration


def test_bootstrap_hashes_password_and_refuses_repeat(db, monkeypatch):
    answers = iter(["admin", "Administrator", "other", "Other Administrator"])
    monkeypatch.setattr("builtins.input", lambda _: next(answers))
    monkeypatch.setattr(bootstrap, "getpass", lambda _: "secure-admin-password")
    monkeypatch.setattr(bootstrap, "get_engine", lambda: None)
    monkeypatch.setattr(bootstrap, "Session", lambda _: nullcontext(db))
    bootstrap.main()
    admin = db.scalar(select(User).where(User.username == "admin"))
    assert admin.role == UserRole.ADMIN
    assert not admin.must_change_password
    assert verify_password("secure-admin-password", admin.password_hash)
    with pytest.raises(SystemExit, match="already exists"):
        bootstrap.main()


def test_bootstrap_rejects_short_password(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda _: "admin")
    monkeypatch.setattr(bootstrap, "getpass", lambda _: "short")
    with pytest.raises(SystemExit, match="12–1024"):
        bootstrap.main()
