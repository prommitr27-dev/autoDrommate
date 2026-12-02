# pi — Raspberry Pi 5 (Gun)

**งานปัจจุบัน (Joo 2026-12-02): เขียนระบบ Pi ใหม่ทั้งหมด ยกเว้นเว็บ → [`GUN_TASK.md`](GUN_TASK.md)**

Planned layout:
```
pi/
  config.yaml      # thresholds, ports, camera settings + source of each value
  link/            # USB serial to ESP32 (frame doc 20 §2)
  mission/         # state machine (doc 20 §4)
  vision/          # tape look-ahead
  ocr/             # meter reading (rewrite or keep PaddleOCR: ask Joo first — GUN_TASK.md)
  dormmate_web_legacy/  # old web, reused (not rewritten)
  dashboard/
  logs/            # CSV per run (gitignored)
  REQUESTS.md      # changes Gun needs outside this folder
```
Rules for people and AI tools: `../AGENTS.md`, `AGENTS.md`.
