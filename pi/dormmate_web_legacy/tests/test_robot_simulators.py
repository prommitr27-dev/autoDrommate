from pathlib import Path

import pytest

from scripts.robot.common import robot_path
from scripts.robot.esp32_simulator import command_label
from scripts.robot.pi_simulator import capture_payload, is_capture_command, multipart_body


def test_esp32_simulator_accepts_only_command_messages():
    assert command_label({"type": "command", "command": "STOP"}) == "STOP"
    assert command_label({"type": "status"}) is None


def test_pi_simulator_builds_capture_payload_and_multipart(tmp_path: Path):
    image = tmp_path / "sample.jpg"
    image.write_bytes(b"sample")
    payload = capture_payload(image, "126.7", "0.91")
    body, boundary = multipart_body(image, payload)
    assert payload["pi_ocr_value"] == "126.7"
    assert payload["pi_ocr_confidence"] == "0.91"
    assert b"pi_ocr_value" in body and b"sample.jpg" in body
    assert boundary.encode() in body
    assert is_capture_command({"type": "command", "command": "CAPTURE_METER"})


def test_pi_simulator_requires_an_existing_sample_image(tmp_path: Path):
    with pytest.raises(RuntimeError, match="ROBOT_PI_SAMPLE_IMAGE"):
        capture_payload(tmp_path / "missing.jpg", "126.7", "0.91")


def test_simulators_use_demo_api_prefix_by_default(monkeypatch):
    monkeypatch.delenv("DORMMATE_ROBOT_API_PREFIX", raising=False)
    assert robot_path("/robot/device/pi") == "/api/robot/device/pi"
