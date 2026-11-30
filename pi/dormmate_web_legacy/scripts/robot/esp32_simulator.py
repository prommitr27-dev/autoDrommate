"""Development-only ESP32 relay simulator. Never prints credentials."""

import asyncio
import json
from typing import Any

from scripts.robot.common import required_environment, robot_path, websocket_url


def command_label(message: dict[str, Any]) -> str | None:
    if message.get("type") != "command" or not isinstance(message.get("command"), str):
        return None
    return message["command"]


async def run() -> None:
    try:
        import websockets
    except ImportError as error:
        raise RuntimeError(
            'Install simulator support: python -m pip install -e ".[robot]"'
        ) from error
    base_url = required_environment("DORMMATE_ROBOT_BASE_URL")
    token = required_environment("ROBOT_ESP32_TOKEN")
    url = websocket_url(base_url, robot_path("/robot/device/esp32"), token)
    while True:
        try:
            async with websockets.connect(url) as socket:
                print("ESP32 SIM: connected")
                while True:
                    message = json.loads(await socket.recv())
                    command = command_label(message)
                    if command:
                        print(f"ESP32 SIM: {command}")
        except (TimeoutError, OSError):
            print("ESP32 SIM: connection lost; retrying shortly")
            await asyncio.sleep(2)


if __name__ == "__main__":
    asyncio.run(run())
