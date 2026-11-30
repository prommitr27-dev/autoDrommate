"""Replaceable, server-side LINE ID-token verification."""

import json
from dataclasses import dataclass
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from fastapi import HTTPException

from app.core.config import get_settings


@dataclass(frozen=True)
class VerifiedLineIdentity:
    line_user_id: str
    display_name: str | None = None
    picture_url: str | None = None


class LineIdentityVerifier:
    def verify_id_token(self, raw_id_token: str) -> VerifiedLineIdentity:
        settings = get_settings()
        if not settings.line_login_channel_id:
            raise HTTPException(503, "LINE login is not configured")
        body = urlencode(
            {"id_token": raw_id_token, "client_id": settings.line_login_channel_id}
        ).encode()
        request = Request("https://api.line.me/oauth2/v2.1/verify", data=body, method="POST")
        try:
            with urlopen(request, timeout=5) as response:  # no token logging or retries
                payload = json.loads(response.read())
        except Exception:
            raise HTTPException(401, "LINE token verification failed") from None
        subject = payload.get("sub")
        audience = payload.get("aud")
        if (
            not isinstance(subject, str)
            or not subject
            or audience != settings.line_login_channel_id
        ):
            raise HTTPException(401, "LINE token verification failed")
        return VerifiedLineIdentity(subject, payload.get("name"), payload.get("picture"))


def get_line_identity_verifier() -> LineIdentityVerifier:
    return LineIdentityVerifier()
