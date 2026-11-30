from io import BytesIO

import pytest
from PIL import Image

from app.core.security import create_access_token, hash_password
from app.main import app
from app.models import Room, User, UserRole
from app.storage import GoogleCloudMeterImageStorage, get_meter_image_storage

pytestmark = pytest.mark.integration


class NotFound(Exception):
    pass


class FakeBlob:
    def __init__(self, objects, name):
        self.objects = objects
        self.name = name

    def upload_from_string(self, content, content_type):
        self.objects[self.name] = (content, content_type)

    def download_as_bytes(self):
        if self.name not in self.objects:
            raise NotFound()
        return self.objects[self.name][0]

    def exists(self):
        return self.name in self.objects

    def delete(self):
        if self.name not in self.objects:
            raise NotFound()
        del self.objects[self.name]


class FakeClient:
    def __init__(self):
        self.objects = {}

    def bucket(self, name):
        assert name == "private-meter-images"
        return self

    def blob(self, name):
        return FakeBlob(self.objects, name)


def headers(user):
    return {"Authorization": f"Bearer {create_access_token(user)}"}


def jpeg_bytes():
    output = BytesIO()
    Image.new("RGB", (16, 16), "white").save(output, format="JPEG")
    return output.getvalue()


def test_private_gcs_storage_preserves_protected_image_authorization(client, db):
    admin = User(
        username="gcs-admin",
        full_name="GCS Admin",
        password_hash=hash_password("admin-password"),
        role=UserRole.ADMIN,
        must_change_password=False,
    )
    resident = User(
        username="gcs-resident",
        full_name="GCS Resident",
        password_hash=hash_password("resident-password"),
        role=UserRole.RESIDENT,
        must_change_password=False,
    )
    room = Room(room_number="GCS-101", floor=1)
    db.add_all([admin, resident, room])
    db.commit()
    storage = GoogleCloudMeterImageStorage("private-meter-images", client=FakeClient())
    app.dependency_overrides[get_meter_image_storage] = lambda: storage
    try:
        meter = client.post(
            "/admin/meters",
            headers=headers(admin),
            json={"room_id": room.id, "type": "electricity"},
        ).json()
        uploaded = client.post(
            f"/admin/meters/{meter['id']}/readings",
            headers=headers(admin),
            files={"image": ("reading.jpg", jpeg_bytes(), "image/jpeg")},
        )
        assert uploaded.status_code == 201
        payload = uploaded.json()
        assert payload["raw_image_url"].startswith("/admin/meter-readings/")
        assert "private-meter-images" not in str(payload)
        assert "raw_image_key" not in payload
        assert client.get(payload["raw_image_url"], headers=headers(admin)).status_code == 200
        assert client.get(payload["raw_image_url"], headers=headers(resident)).status_code == 403
    finally:
        app.dependency_overrides.pop(get_meter_image_storage, None)
