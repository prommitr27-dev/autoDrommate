# pi — Raspberry Pi 5 (Gun)

Planned layout:
```
pi/
  config.yaml      # thresholds, ports, camera settings + source of each value
  link/            # USB serial to ESP32 (frame doc 20 §2)
  mission/         # state machine (doc 20 §4)
  vision/          # tape look-ahead
  ocr/             # meter reading (from reference/old_robot/ocr)
  dashboard/
  logs/            # CSV per run (gitignored)
  REQUESTS.md      # changes Gun needs outside this folder
```
Rules for people and AI tools: `../AGENTS.md`, `AGENTS.md`.
