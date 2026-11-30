from decimal import Decimal
from functools import lru_cache
from urllib.parse import quote, urlparse

from pydantic import Field, SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Local development normally supplies DATABASE_URL. Cloud Run can instead use the
    # Cloud SQL Unix socket inputs below, with DATABASE_PASSWORD from a secret binding.
    database_url: str = ""
    instance_connection_name: str = ""
    database_name: str = ""
    database_user: str = ""
    database_password: SecretStr | None = None
    jwt_secret_key: SecretStr
    jwt_access_token_expire_minutes: int = Field(default=30, ge=1, le=1440)
    cors_allowed_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    meter_image_storage_path: str = "storage/meter-images"
    meter_image_max_upload_bytes: int = Field(default=10 * 1024 * 1024, ge=1, le=100 * 1024 * 1024)
    meter_image_storage_backend: str = "local"
    gcs_meter_image_bucket: str | None = None
    gcs_meter_image_object_prefix: str = "meter-images"
    demo_serve_frontend: bool = False
    demo_frontend_dist_path: str = "frontend/dist"
    meter_ocr_engine: str = "tesseract"
    meter_detector_model_path: str = ""
    ocr_auto_review_threshold: Decimal = Field(default=Decimal("0.90"), ge=0, le=1)
    ocr_low_confidence_threshold: Decimal = Field(default=Decimal("0.60"), ge=0, le=1)
    line_login_channel_id: str = ""
    line_login_channel_secret: SecretStr | None = None
    line_messaging_channel_access_token: SecretStr | None = None
    # The public endpoint remains useful for LINE Console configuration. Notification
    # links use the permanent MINI App URL below so they open in the LINE client.
    line_mini_app_url: str = ""
    line_mini_app_liff_url: str = ""
    public_frontend_url: str = ""
    promptpay_proxy_type: str = ""
    promptpay_proxy_value: SecretStr | None = None
    robot_esp32_token: SecretStr | None = None
    robot_pi_token: SecretStr | None = None

    @field_validator("database_url")
    @classmethod
    def require_postgresql(cls, value: str) -> str:
        if value and not value.startswith("postgresql+psycopg://"):
            raise ValueError("DATABASE_URL must use postgresql+psycopg://")
        return value

    @field_validator("meter_image_storage_backend")
    @classmethod
    def valid_storage_backend(cls, value: str) -> str:
        normalized = value.lower().strip()
        if normalized not in {"local", "gcs"}:
            raise ValueError("METER_IMAGE_STORAGE_BACKEND must be local or gcs")
        return normalized

    @field_validator("cors_allowed_origins")
    @classmethod
    def valid_cors_origins(cls, value: str) -> str:
        origins = [origin.strip() for origin in value.split(",") if origin.strip()]
        if not origins:
            raise ValueError("CORS_ALLOWED_ORIGINS must include at least one origin")
        if "*" in origins or any(
            not origin.startswith(("http://", "https://")) for origin in origins
        ):
            raise ValueError("CORS_ALLOWED_ORIGINS must contain explicit http(s) origins, never *")
        return ",".join(origins)

    @field_validator("line_mini_app_liff_url")
    @classmethod
    def valid_line_mini_app_liff_url(cls, value: str) -> str:
        normalized = value.rstrip("/")
        if not normalized:
            return ""
        parsed = urlparse(normalized)
        if (
            parsed.scheme != "https"
            or parsed.netloc != "miniapp.line.me"
            or not parsed.path.strip("/")
            or parsed.query
            or parsed.fragment
        ):
            raise ValueError(
                "LINE_MINI_APP_LIFF_URL must be an https://miniapp.line.me/{liffId} URL"
            )
        return normalized

    @model_validator(mode="after")
    def validate_production_configuration(self):
        if not self.database_url:
            required = {
                "INSTANCE_CONNECTION_NAME": self.instance_connection_name,
                "DATABASE_NAME": self.database_name,
                "DATABASE_USER": self.database_user,
                "DATABASE_PASSWORD": self.database_password,
            }
            missing = [name for name, value in required.items() if not value]
            if missing:
                raise ValueError("Set DATABASE_URL or Cloud SQL settings: " + ", ".join(missing))
        if self.meter_image_storage_backend == "gcs" and not self.gcs_meter_image_bucket:
            raise ValueError("GCS_METER_IMAGE_BUCKET is required when storage backend is gcs")
        if not self.gcs_meter_image_object_prefix.strip("/"):
            raise ValueError("GCS_METER_IMAGE_OBJECT_PREFIX must not be empty")
        return self

    @field_validator("jwt_secret_key")
    @classmethod
    def require_secret(cls, value: SecretStr) -> SecretStr:
        secret = value.get_secret_value()
        if len(secret) < 32 or secret.startswith("replace-with-"):
            raise ValueError("Set a random JWT_SECRET_KEY of at least 32 characters")
        return value

    @property
    def cors_origins(self) -> list[str]:
        return [origin.strip() for origin in self.cors_allowed_origins.split(",") if origin.strip()]

    @property
    def resolved_database_url(self) -> str:
        """Use DATABASE_URL directly, or construct a Cloud SQL Unix-socket URL safely."""
        if self.database_url:
            return self.database_url
        assert self.database_password is not None  # enforced by model validation
        user = quote(self.database_user, safe="")
        password = quote(self.database_password.get_secret_value(), safe="")
        database = quote(self.database_name, safe="")
        socket = f"/cloudsql/{self.instance_connection_name}"
        return f"postgresql+psycopg://{user}:{password}@/{database}?host={socket}"


@lru_cache
def get_settings() -> Settings:
    return Settings()
