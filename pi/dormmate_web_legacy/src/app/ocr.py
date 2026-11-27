from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from io import BytesIO
from typing import Protocol

from PIL import Image, ImageEnhance, ImageOps

from app.models import MeterType


@dataclass(frozen=True)
class OcrResult:
    value: Decimal | None
    confidence: Decimal | None
    cropped_image: bytes | None
    cropped_image_content_type: str | None
    engine: str
    error_reason: str | None = None


class MeterDisplayDetector(Protocol):
    def crop(self, image: Image.Image, meter_type: MeterType) -> Image.Image | None: ...


class CenterDisplayDetector:
    """Fallback detector: retain the middle 80% where display panels commonly appear."""

    def crop(self, image: Image.Image, meter_type: MeterType) -> Image.Image | None:
        del meter_type
        width, height = image.size
        if width < 20 or height < 20:
            return None
        return image.crop((width // 10, height // 10, width - width // 10, height - height // 10))


class MeterReader(Protocol):
    def read(self, image: bytes, meter_type: MeterType, metadata: dict[str, str]) -> OcrResult: ...


def preprocess(image: Image.Image) -> Image.Image:
    image = ImageOps.exif_transpose(image).convert("L")
    image = ImageEnhance.Contrast(image).enhance(1.5)
    if max(image.size) < 1600:
        image = image.resize((image.width * 2, image.height * 2))
    return image


def encode_png(image: Image.Image) -> bytes:
    output = BytesIO()
    image.save(output, format="PNG")
    return output.getvalue()


def parse_meter_value(text: str) -> Decimal | None:
    normalized = text.strip().replace(",", ".")
    if not normalized or normalized.count(".") > 1:
        return None
    if normalized.startswith("."):
        normalized = f"0{normalized}"
    if not normalized.replace(".", "", 1).isdigit():
        return None
    try:
        value = Decimal(normalized)
    except InvalidOperation:
        return None
    if value < 0 or value.as_tuple().exponent < -3 or len(value.as_tuple().digits) > 14:
        return None
    return value


class TesseractMeterReader:
    """Optional baseline; imports and executable checks happen only while processing."""

    def __init__(self, detector: MeterDisplayDetector | None = None):
        self.detector = detector or CenterDisplayDetector()

    def read(self, image: bytes, meter_type: MeterType, metadata: dict[str, str]) -> OcrResult:
        del metadata
        try:
            import pytesseract
        except ImportError:
            return OcrResult(
                None, None, None, None, "tesseract", "Optional pytesseract package is not installed"
            )
        try:
            original = Image.open(BytesIO(image))
            crop = self.detector.crop(original, meter_type)
            if crop is None:
                return OcrResult(
                    None, None, None, None, "tesseract", "No display crop could be produced"
                )
            crop_bytes = encode_png(crop)
            data = pytesseract.image_to_data(
                preprocess(crop),
                config="--psm 7 -c tessedit_char_whitelist=0123456789.,",
                output_type=pytesseract.Output.DICT,
            )
        except Exception as error:
            return OcrResult(
                None, None, None, None, "tesseract", f"OCR unavailable: {type(error).__name__}"
            )
        candidates: list[tuple[Decimal, Decimal]] = []
        for text, confidence in zip(data.get("text", []), data.get("conf", []), strict=False):
            value = parse_meter_value(text)
            try:
                confidence_value = Decimal(str(confidence))
            except InvalidOperation:
                continue
            if value is not None and confidence_value >= 0:
                candidates.append((value, confidence_value / Decimal("100")))
        if len(candidates) != 1:
            return OcrResult(
                None,
                None,
                crop_bytes,
                "image/png",
                "tesseract",
                "OCR did not produce one unambiguous meter value",
            )
        value, confidence = candidates[0]
        return OcrResult(value, confidence, crop_bytes, "image/png", "tesseract")


class UnavailableMeterReader:
    def __init__(self, reason: str):
        self.reason = reason

    def read(self, image: bytes, meter_type: MeterType, metadata: dict[str, str]) -> OcrResult:
        del image, meter_type, metadata
        return OcrResult(None, None, None, None, "unavailable", self.reason)
