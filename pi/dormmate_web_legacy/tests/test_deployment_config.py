import pytest
from pydantic import ValidationError

from app.core.config import Settings
from app.storage import (
    GoogleCloudMeterImageStorage,
    LocalMeterImageStorage,
    get_meter_image_storage,
)


class NotFound(Exception):
    pass


class FakeBlob:
    def __init__(self, objects: dict[str, tuple[bytes, str]], name: str):
        self.objects = objects
        self.name = name

    def upload_from_string(self, content: bytes, content_type: str):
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


class FakeBucket:
    def __init__(self):
        self.objects: dict[str, tuple[bytes, str]] = {}

    def blob(self, name: str):
        return FakeBlob(self.objects, name)


class FakeClient:
    def __init__(self):
        self.created_bucket = FakeBucket()

    def bucket(self, name: str):
        assert name == "private-meter-images"
        return self.created_bucket


def settings(**overrides) -> Settings:
    values = {
        "database_url": "postgresql+psycopg://user:password@localhost/dormitory",
        "jwt_secret_key": "a" * 32,
    }
    values.update(overrides)
    return Settings(**values)


def test_local_storage_read_exists_and_missing_delete_are_safe(tmp_path):
    storage = LocalMeterImageStorage(root=tmp_path, max_upload_bytes=1024)
    storage.write("raw/local.jpg", b"local", "image/jpeg")
    assert storage.read("raw/local.jpg") == b"local"
    assert storage.exists("raw/local.jpg")
    storage.delete("raw/local.jpg")
    storage.delete("raw/local.jpg")
    assert storage.read("raw/local.jpg") is None


def test_gcs_storage_keeps_bucket_paths_private_and_handles_missing_objects():
    client = FakeClient()
    storage = GoogleCloudMeterImageStorage(
        "private-meter-images",
        object_prefix="dormmate-images",
        client=client,
        max_upload_bytes=1024,
    )
    storage.write("raw/reading.jpg", b"image", "image/jpeg")
    assert client.created_bucket.objects == {
        "dormmate-images/raw/reading.jpg": (b"image", "image/jpeg")
    }
    assert storage.read("raw/reading.jpg") == b"image"
    assert storage.exists("raw/reading.jpg")
    crop = storage.save_generated(b"crop", "image/png")
    assert crop.key.startswith("cropped/")
    assert client.created_bucket.objects[f"dormmate-images/{crop.key}"] == (b"crop", "image/png")
    storage.delete(crop.key)
    assert storage.read("raw/missing.jpg") is None
    assert not storage.exists("raw/missing.jpg")
    storage.delete("raw/reading.jpg")
    storage.delete("raw/reading.jpg")
    assert not storage.exists("raw/reading.jpg")


def test_gcs_rejects_invalid_object_keys_without_provider_path_exposure():
    storage = GoogleCloudMeterImageStorage("private-meter-images", client=FakeClient())
    with pytest.raises(ValueError, match="Invalid image storage key"):
        storage.read("../secret")


def test_storage_backend_and_cors_configuration_validation():
    configured = settings(
        meter_image_storage_backend="gcs",
        gcs_meter_image_bucket="private-meter-images",
        cors_allowed_origins="https://app.example.com,https://preview.example.pages.dev",
    )
    assert configured.meter_image_storage_backend == "gcs"
    assert configured.cors_origins == [
        "https://app.example.com",
        "https://preview.example.pages.dev",
    ]
    with pytest.raises(ValidationError, match="GCS_METER_IMAGE_BUCKET"):
        settings(meter_image_storage_backend="gcs")
    with pytest.raises(ValidationError, match=r"never \*"):
        settings(cors_allowed_origins="*")


def test_line_mini_app_permanent_url_requires_the_line_mini_app_origin():
    configured = settings(
        line_mini_app_liff_url="https://miniapp.line.me/example-liff-id/",
    )
    assert configured.line_mini_app_liff_url == "https://miniapp.line.me/example-liff-id"
    with pytest.raises(ValidationError, match="LINE_MINI_APP_LIFF_URL"):
        settings(line_mini_app_liff_url="https://example.trycloudflare.com")


def test_cloud_sql_socket_url_is_constructed_without_hardcoded_values():
    configured = settings(
        database_url="",
        instance_connection_name="example-project:asia-southeast1:dormmate",
        database_name="dormitory",
        database_user="dormitory-user",
        database_password="password with spaces",
    )
    assert configured.resolved_database_url == (
        "postgresql+psycopg://dormitory-user:password%20with%20spaces@/dormitory"
        "?host=/cloudsql/example-project:asia-southeast1:dormmate"
    )


def test_local_backend_is_selected_by_default(monkeypatch):
    from app.core.config import get_settings

    monkeypatch.setenv("METER_IMAGE_STORAGE_BACKEND", "local")
    get_settings.cache_clear()
    get_meter_image_storage.cache_clear()
    try:
        assert isinstance(get_meter_image_storage(), LocalMeterImageStorage)
    finally:
        get_meter_image_storage.cache_clear()
        get_settings.cache_clear()


def test_gcs_backend_selection_does_not_require_credentials_until_runtime(monkeypatch):
    import app.storage as storage_module
    from app.core.config import get_settings

    selected: dict[str, str] = {}

    class SelectedGcsStorage:
        def __init__(self, bucket_name, object_prefix):
            selected["bucket"] = bucket_name
            selected["prefix"] = object_prefix

    monkeypatch.setattr(storage_module, "GoogleCloudMeterImageStorage", SelectedGcsStorage)
    monkeypatch.setenv("METER_IMAGE_STORAGE_BACKEND", "gcs")
    monkeypatch.setenv("GCS_METER_IMAGE_BUCKET", "private-meter-images")
    monkeypatch.setenv("GCS_METER_IMAGE_OBJECT_PREFIX", "images")
    get_settings.cache_clear()
    get_meter_image_storage.cache_clear()
    try:
        assert isinstance(get_meter_image_storage(), SelectedGcsStorage)
        assert selected == {"bucket": "private-meter-images", "prefix": "images"}
    finally:
        get_meter_image_storage.cache_clear()
        get_settings.cache_clear()


def test_invalid_cloud_sql_configuration_fails_before_application_startup():
    with pytest.raises(ValidationError, match="INSTANCE_CONNECTION_NAME"):
        settings(database_url="")
