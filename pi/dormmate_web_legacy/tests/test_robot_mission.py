import pytest

from app.core.config import get_settings
from app.core.security import create_access_token, hash_password
from app.models import User, UserRole
from app.robot import mission

pytestmark = pytest.mark.integration


@pytest.fixture
def admin(db) -> User:
    user = User(
        username="robot-mission-admin",
        full_name="Robot Mission Admin",
        password_hash=hash_password("admin-secure-password"),
        role=UserRole.ADMIN,
        must_change_password=False,
    )
    db.add(user)
    db.commit()
    return user


@pytest.fixture(autouse=True)
def empty_mission():
    mission.report = None
    mission.updated_at = None
    yield
    mission.report = None
    mission.updated_at = None


def admin_headers(user: User) -> dict[str, str]:
    return {"Authorization": f"Bearer {create_access_token(user)}"}


def pi_headers(monkeypatch) -> dict[str, str]:
    monkeypatch.setenv("ROBOT_PI_TOKEN", "pi-test-token")
    get_settings.cache_clear()
    return {"X-Robot-Token": "pi-test-token"}


def test_mission_is_empty_until_the_pi_reports(client, admin):
    response = client.get("/robot/mission", headers=admin_headers(admin))
    assert response.status_code == 200
    body = response.json()
    assert body["state"] is None
    assert body["meters"] == []
    assert body["updated_at"] is None


def test_pi_report_is_shown_to_admin_with_image_links(client, admin, monkeypatch):
    report = {
        "state": "PERIMETER",
        "current_meter": 4,
        "battery_v": 11.8,
        "meters": [
            {"index": 2, "kind": "water", "value": "1307", "capture_id": 12},
            {"index": 1, "kind": "water", "value": "0482", "capture_id": 11},
        ],
    }
    response = client.post("/robot/device/pi/mission", json=report, headers=pi_headers(monkeypatch))
    assert response.status_code == 200, response.text

    body = client.get("/robot/mission", headers=admin_headers(admin)).json()
    assert body["state"] == "PERIMETER"
    assert body["current_meter"] == 4
    assert body["battery_v"] == 11.8
    assert [meter["index"] for meter in body["meters"]] == [1, 2]
    assert body["meters"][0]["image_url"] == "/robot/captures/11/image"
    assert body["updated_at"] is not None


def test_mission_report_rejects_wrong_token_and_bad_values(client, monkeypatch):
    pi_headers(monkeypatch)
    wrong = client.post(
        "/robot/device/pi/mission",
        json={"state": "DONE"},
        headers={"X-Robot-Token": "wrong"},
    )
    assert wrong.status_code == 401
    bad = client.post(
        "/robot/device/pi/mission",
        json={"state": "DONE", "current_meter": 7},
        headers={"X-Robot-Token": "pi-test-token"},
    )
    assert bad.status_code == 422


def test_start_and_stop_need_the_pi_online(client, admin):
    for action in ("start", "stop"):
        response = client.post(f"/robot/mission/{action}", headers=admin_headers(admin))
        assert response.status_code == 409
