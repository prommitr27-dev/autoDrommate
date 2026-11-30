"""Replaceable LINE Messaging API adapter; never logs credentials or payloads."""

import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from app.core.config import get_settings


class LineMessagingClient:
    def send_bill_ready(
        self, line_user_id: str, payload: dict
    ) -> tuple[bool, str | None, str | None]:
        token = get_settings().line_messaging_channel_access_token
        if (
            token is None
            or not token.get_secret_value()
            or not get_settings().line_mini_app_liff_url
        ):
            return False, "unavailable", "LINE Messaging API is not configured"
        request = Request(
            "https://api.line.me/v2/bot/message/push",
            data=json.dumps({"to": line_user_id, "messages": [payload]}).encode(),
            method="POST",
            headers={
                "Authorization": f"Bearer {token.get_secret_value()}",
                "Content-Type": "application/json",
            },
        )
        try:
            with urlopen(request, timeout=5) as response:
                return (200 <= response.status < 300, None, None)
        except HTTPError:
            return False, "line_rejected", "LINE rejected the notification"
        except URLError:
            return False, "network_error", "LINE delivery network failure"
        except Exception:
            return False, "delivery_error", "LINE delivery failed"


def get_line_messaging_client():
    return LineMessagingClient()
