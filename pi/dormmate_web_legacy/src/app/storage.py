from abc import ABC, abstractmethod
from dataclasses import dataclass
from functools import lru_cache
from io import BytesIO
from pathlib import Path
from uuid import uuid4

from fastapi import HTTPException, UploadFile
from PIL import Image, UnidentifiedImageError

from app.core.config import get_settings

_IMAGE_TYPES = {
    "JPEG": ("image/jpeg", ".jpg"),
    "PNG": ("image/png", ".png"),
    "WEBP": ("image/webp", ".webp"),
}


@dataclass(frozen=True)
class StoredImage:
    key: str
    content_type: str


class MeterImageStorage(ABC):
    """Private meter-image storage boundary shared by local and GCS implementations."""

    def __init__(self, max_upload_bytes: int | None = None):
        self.max_upload_bytes = max_upload_bytes or get_settings().meter_image_max_upload_bytes

    async def save(self, upload: UploadFile) -> StoredImage:
        content = await upload.read(self.max_upload_bytes + 1)
        if len(content) > self.max_upload_bytes:
            raise HTTPException(
                413, f"Image exceeds the {self.max_upload_bytes // (1024 * 1024)} MB upload limit"
            )
        try:
            image = Image.open(BytesIO(content))
            image.verify()
            image_type = _IMAGE_TYPES.get(image.format or "")
        except (UnidentifiedImageError, OSError, ValueError):
            image_type = None
        if image_type is None:
            raise HTTPException(422, "Upload a valid JPEG, PNG, or WebP image")
        content_type, extension = image_type
        key = f"raw/{uuid4().hex}{extension}"
        self.write(key, content, content_type)
        return StoredImage(key=key, content_type=content_type)

    def save_generated(
        self, content: bytes, content_type: str, extension: str = ".png"
    ) -> StoredImage:
        """Store trusted pipeline output using the same opaque-key boundary as uploads."""
        if content_type not in {"image/jpeg", "image/png", "image/webp"}:
            raise ValueError("Unsupported generated image type")
        key = f"cropped/{uuid4().hex}{extension}"
        self.write(key, content, content_type)
        return StoredImage(key=key, content_type=content_type)

    @abstractmethod
    def write(self, key: str, content: bytes, content_type: str) -> None:
        """Write a private object at a validated opaque key."""

    @abstractmethod
    def read(self, key: str) -> bytes | None:
        """Return object contents, or None when the object is absent."""

    @abstractmethod
    def exists(self, key: str) -> bool:
        """Return whether a validated object key exists without exposing a provider path."""

    @abstractmethod
    def delete(self, key: str) -> None:
        """Best-effort cleanup; deleting a missing object is safe."""


class LocalMeterImageStorage(MeterImageStorage):
    """Local development implementation. The directory is never served publicly."""

    def __init__(self, root: Path | None = None, max_upload_bytes: int | None = None):
        super().__init__(max_upload_bytes)
        settings = get_settings()
        self.root = (root or Path(settings.meter_image_storage_path)).resolve()

    def write(self, key: str, content: bytes, content_type: str) -> None:
        del content_type
        path = self._path(key)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)

    def read(self, key: str) -> bytes | None:
        path = self.path_for(key)
        return None if path is None else path.read_bytes()

    def exists(self, key: str) -> bool:
        return self.path_for(key) is not None

    def path_for(self, key: str) -> Path | None:
        """Local-only compatibility helper; application code must use read/exists."""
        try:
            path = self._path(key)
        except ValueError:
            return None
        return path if path.is_file() else None

    def delete(self, key: str) -> None:
        path = self.path_for(key)
        if path:
            path.unlink(missing_ok=True)

    def _path(self, key: str) -> Path:
        _validate_key(key)
        candidate = (self.root / key).resolve()
        if self.root != candidate and self.root not in candidate.parents:
            raise ValueError("Invalid image storage key")
        return candidate


class GoogleCloudMeterImageStorage(MeterImageStorage):
    """Private GCS adapter that uses ADC/workload identity when no client is injected."""

    def __init__(
        self,
        bucket_name: str,
        object_prefix: str = "meter-images",
        max_upload_bytes: int | None = None,
        client=None,
    ):
        super().__init__(max_upload_bytes)
        self.bucket_name = bucket_name
        self.object_prefix = object_prefix.strip("/")
        if not self.object_prefix:
            raise ValueError("GCS meter image object prefix must not be empty")
        if client is None:
            try:
                from google.cloud import storage
            except ImportError as exc:
                raise RuntimeError(
                    "Install google-cloud-storage to use METER_IMAGE_STORAGE_BACKEND=gcs"
                ) from exc
            client = storage.Client()
        self.bucket = client.bucket(bucket_name)

    def write(self, key: str, content: bytes, content_type: str) -> None:
        self._blob(key).upload_from_string(content, content_type=content_type)

    def read(self, key: str) -> bytes | None:
        try:
            return self._blob(key).download_as_bytes()
        except Exception as exc:
            if _is_not_found(exc):
                return None
            raise

    def exists(self, key: str) -> bool:
        try:
            return bool(self._blob(key).exists())
        except Exception as exc:
            if _is_not_found(exc):
                return False
            raise

    def delete(self, key: str) -> None:
        try:
            self._blob(key).delete()
        except Exception as exc:
            if not _is_not_found(exc):
                raise

    def _blob(self, key: str):
        _validate_key(key)
        return self.bucket.blob(f"{self.object_prefix}/{key}")


def _validate_key(key: str) -> None:
    parts = Path(key).parts
    if (
        not key
        or key.startswith(("/", "\\"))
        or ".." in parts
        or parts[0] not in {"raw", "cropped"}
    ):
        raise ValueError("Invalid image storage key")


def _is_not_found(exc: Exception) -> bool:
    # Avoid a hard dependency on Google libraries for local development and deterministic tests.
    return exc.__class__.__name__ == "NotFound" or getattr(exc, "code", None) == 404


@lru_cache
def get_meter_image_storage() -> MeterImageStorage:
    settings = get_settings()
    if settings.meter_image_storage_backend == "gcs":
        return GoogleCloudMeterImageStorage(
            bucket_name=settings.gcs_meter_image_bucket or "",
            object_prefix=settings.gcs_meter_image_object_prefix,
        )
    return LocalMeterImageStorage()
