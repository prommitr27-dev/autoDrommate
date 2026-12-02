# pi — Raspberry Pi 5 (Gun)

**งานปัจจุบันของกัน (Joo 2026-12-02): ทำเว็บอย่างเดียว ต่อจาก `dormmate_web_legacy/` — Start + อยู่มิเตอร์ไหน + ข้อมูลจากหุ่น → [`GUN_TASK.md`](GUN_TASK.md). OCR + YOLO = Joo.**

Planned layout:
```
pi/
  config.yaml      # thresholds, ports, camera settings + source of each value
  link/            # USB serial to ESP32 (frame doc 20 §2)
  mission/         # state machine (doc 20 §4)
  vision/          # tape look-ahead
  ocr/             # meter reading — Joo (with YOLO)
  dormmate_web_legacy/  # Gun's web, continued
  dashboard/
  logs/            # CSV per run (gitignored)
  REQUESTS.md      # changes Gun needs outside this folder
```
Rules for people and AI tools: `../AGENTS.md`, `AGENTS.md`.
