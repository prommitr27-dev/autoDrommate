"""PromptPay EMV payload and in-memory QR rendering; no payment confirmation occurs here."""

from decimal import ROUND_HALF_UP, Decimal
from io import BytesIO

import qrcode

from app.core.config import get_settings


class PromptPayConfigurationError(ValueError):
    pass


def field(tag: str, value: str) -> str:
    return f"{tag}{len(value):02d}{value}"


def crc16_ccitt(value: str) -> str:
    crc = 0xFFFF
    for byte in value.encode("ascii"):
        crc ^= byte << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021) & 0xFFFF if crc & 0x8000 else (crc << 1) & 0xFFFF
    return f"{crc:04X}"


class PromptPayQrService:
    def receiver(self) -> tuple[str, str]:
        settings = get_settings()
        value = settings.promptpay_proxy_value
        if value is None or not settings.promptpay_proxy_type:
            raise PromptPayConfigurationError("PromptPay is not configured for this dormitory.")
        return settings.promptpay_proxy_type, value.get_secret_value()

    def generate_payload(self, amount: Decimal) -> str:
        proxy_type, proxy_value = self.receiver()
        digits = "".join(character for character in proxy_value if character.isdigit())
        if proxy_type == "phone" and len(digits) == 10 and digits.startswith("0"):
            receiver = field("00", "A000000677010111") + field("01", f"0066{digits[1:]}")
        elif proxy_type in {"national_id", "tax_id"} and len(digits) == 13:
            receiver = field("00", "A000000677010111") + field("02", digits)
        else:
            raise PromptPayConfigurationError("PromptPay receiver configuration is invalid.")
        formatted_amount = amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        payload = "".join(
            [
                field("00", "01"),
                field("01", "12"),
                field("29", receiver),
                field("53", "764"),
                field("54", f"{formatted_amount:.2f}"),
                field("58", "TH"),
                "6304",
            ]
        )
        return payload + crc16_ccitt(payload)

    def png(self, amount: Decimal) -> bytes:
        image = qrcode.make(self.generate_payload(amount))
        output = BytesIO()
        image.save(output, format="PNG")
        return output.getvalue()


def get_promptpay_service() -> PromptPayQrService:
    return PromptPayQrService()
