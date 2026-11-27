import os
from urllib.parse import urlparse


def websocket_url(base_url: str, path: str, token: str) -> str:
    parsed = urlparse(base_url.rstrip("/"))
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError("DORMMATE_ROBOT_BASE_URL must be an http(s) URL")
    scheme = "wss" if parsed.scheme == "https" else "ws"
    return f"{scheme}://{parsed.netloc}{path}?token={token}"


def required_environment(name: str) -> str:
    import os

    value = os.getenv(name, "").strip()
    if not value:
        raise RuntimeError(f"Set {name} before starting this simulator.")
    return value


def robot_path(path: str) -> str:
    """Use /api for the demo SPA; set DORMMATE_ROBOT_API_PREFIX= for raw API mode."""
    prefix = os.getenv("DORMMATE_ROBOT_API_PREFIX", "/api").strip().rstrip("/")
    if prefix and not prefix.startswith("/"):
        raise ValueError("DORMMATE_ROBOT_API_PREFIX must start with / or be empty")
    return f"{prefix}{path}"
