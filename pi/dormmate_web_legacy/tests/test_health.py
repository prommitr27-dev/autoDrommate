def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_cors_allows_local_vite_frontend(client):
    response = client.options(
        "/auth/login",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "POST",
        },
    )
    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:5173"


def test_protected_endpoint_requires_authentication(client):
    # Override DB so this test has no database requirement.
    from app.db import get_db
    from app.main import app

    app.dependency_overrides[get_db] = lambda: None
    try:
        assert client.get("/auth/me").status_code == 401
    finally:
        app.dependency_overrides.clear()
