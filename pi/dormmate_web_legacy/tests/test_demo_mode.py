from pathlib import Path

from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app


def demo_settings(dist_path: Path, **overrides) -> Settings:
    values = {
        "database_url": "postgresql+psycopg://user:password@localhost/dormitory",
        "jwt_secret_key": "a" * 32,
        "demo_serve_frontend": True,
        "demo_frontend_dist_path": str(dist_path),
    }
    values.update(overrides)
    return Settings(**values)


def built_frontend(tmp_path: Path) -> Path:
    dist = tmp_path / "dist"
    (dist / "assets").mkdir(parents=True)
    (dist / "index.html").write_text("<html><body>DormMate demo</body></html>")
    (dist / "assets" / "app.js").write_text("console.log('demo')")
    return dist


def test_demo_mode_serves_built_frontend_and_spa_routes(tmp_path):
    app = create_app(demo_settings(built_frontend(tmp_path)))
    with TestClient(app) as client:
        assert client.get("/").text == "<html><body>DormMate demo</body></html>"
        assert client.get("/admin/rooms").text == "<html><body>DormMate demo</body></html>"
        assert client.get("/resident/bills/42").text == "<html><body>DormMate demo</body></html>"
        assert client.get("/assets/app.js").text == "console.log('demo')"


def test_demo_mode_keeps_health_and_api_outside_spa_fallback(tmp_path):
    app = create_app(demo_settings(built_frontend(tmp_path)))
    with TestClient(app) as client:
        assert client.get("/health").json() == {"status": "ok"}
        assert client.get("/api/admin/rooms").status_code == 401
        assert client.get("/api/admin/rooms").headers["content-type"].startswith("application/json")
        assert client.get("/admin/rooms").status_code == 200


def test_production_mode_does_not_enable_spa_serving(tmp_path):
    app = create_app(demo_settings(built_frontend(tmp_path), demo_serve_frontend=False))
    with TestClient(app) as client:
        assert client.get("/health").json() == {"status": "ok"}
        assert client.get("/").status_code == 404
        assert client.get("/admin/rooms").status_code == 401


def test_demo_mode_requires_frontend_build(tmp_path):
    try:
        create_app(demo_settings(tmp_path / "missing"))
    except RuntimeError as error:
        assert "DEMO_SERVE_FRONTEND requires a built frontend" in str(error)
    else:
        raise AssertionError("Expected a missing demo frontend build to fail clearly")
