"""Development-only Pi camera/OCR simulator. Never prints credentials."""

import asyncio
import json
import mimetypes
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from urllib.request import Request, urlopen

from scripts.robot.common import required_environment, robot_path, websocket_url


def capture_payload(image: Path, value: str, confidence: str) -> dict[str, str]:
    if not image.is_file():
        raise RuntimeError(f"ROBOT_PI_SAMPLE_IMAGE does not exist: {image}")
    return {
        "pi_ocr_value": value,
        "pi_ocr_confidence": confidence,
        "captured_at": datetime.now(UTC).isoformat(),
    }


def multipart_body(image: Path, fields: dict[str, str]) -> tuple[bytes, str]:
    boundary = "DormMatePiSimulatorBoundary"
    lines: list[bytes] = []
    for key, value in fields.items():
        lines.extend(
            [
                f"--{boundary}\r\n".encode(),
                f'Content-Disposition: form-data; name="{key}"\r\n\r\n'.encode(),
                value.encode(),
                b"\r\n",
            ]
        )
    content_type = mimetypes.guess_type(image.name)[0] or "application/octet-stream"
    lines.extend(
        [
            f"--{boundary}\r\n".encode(),
            f'Content-Disposition: form-data; name="image"; filename="{image.name}"\r\n'.encode(),
            f"Content-Type: {content_type}\r\n\r\n".encode(),
            image.read_bytes(),
            b"\r\n",
            f"--{boundary}--\r\n".encode(),
        ]
    )
    return b"".join(lines), boundary


def upload_capture(base_url: str, token: str, image: Path, value: str, confidence: str) -> None:
    body, boundary = multipart_body(image, capture_payload(image, value, confidence))
    request = Request(
        f"{base_url.rstrip('/')}{robot_path('/robot/device/pi/captures')}", data=body, method="POST"
    )
    request.add_header("Content-Type", f"multipart/form-data; boundary={boundary}")
    request.add_header("X-Robot-Token", token)
    with urlopen(request, timeout=20) as response:  # nosec B310: explicit configured demo endpoint
        if response.status not in {200, 201}:
            raise RuntimeError(f"Pi capture upload returned HTTP {response.status}")


def is_capture_command(message: dict[str, Any]) -> bool:
    return message.get("type") == "command" and message.get("command") == "CAPTURE_METER"


async def run() -> None:
    try:
        import websockets
    except ImportError as error:
        raise RuntimeError(
            'Install simulator support: python -m pip install -e ".[robot]"'
        ) from error
    import os

    base_url = required_environment("DORMMATE_ROBOT_BASE_URL")
    token = required_environment("ROBOT_PI_TOKEN")
    image = Path(required_environment("ROBOT_PI_SAMPLE_IMAGE"))
    value = os.getenv("ROBOT_PI_FAKE_OCR_VALUE", "126.7")
    confidence = os.getenv("ROBOT_PI_FAKE_CONFIDENCE", "0.91")
    try:
        capture_payload(image, value, confidence)
    except RuntimeError as error:
        print(f"PI SIM: {error}")
        print("PI SIM: Set ROBOT_PI_SAMPLE_IMAGE to a harmless local JPEG, PNG, or WebP image.")
        return
    url = websocket_url(base_url, robot_path("/robot/device/pi"), token)
    while True:
        try:
            async with websockets.connect(url) as socket:
                print("PI SIM: connected")
                while True:
                    message = json.loads(await socket.recv())
                    if is_capture_command(message):
                        await asyncio.to_thread(
                            upload_capture, base_url, token, image, value, confidence
                        )
                        print("PI SIM: uploaded capture")
        except (TimeoutError, OSError):
            print("PI SIM: connection lost; retrying shortly")
            await asyncio.sleep(2)


if __name__ == "__main__":
    asyncio.run(run())
