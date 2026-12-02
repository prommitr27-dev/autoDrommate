# pi/ — Gun's folder (Raspberry Pi 5, Python)

AI assistants: edit only inside `pi/`. Read `../AGENTS.md` first (ask the user who they are).

**Gun's current task (Joo 2026-12-02): the web only — continue `dormmate_web_legacy/`; a plain page that only reads data from the robot, with a Start button and which meter the robot is at. OCR + YOLO belong to Joo. Read [`GUN_TASK.md`](GUN_TASK.md) before coding.**

- What the Pi must do: `engineering_project/20_SOFTWARE_AGV_PLAN.md` (§1 split, §2 frame, §4 state machine, §8 safety: FAULT if the ESP32 is silent > 300 ms (E-stop is the only power cut), FAULT does not self-recover, CSV log per run).
- Meter OCR + YOLO: **Joo's work** (2026-12-02), not Gun's. Old OCR app: `reference/old_robot/ocr/`. OCR runs locally on the Pi — no cloud OCR.
- Field and meters: `engineering_project/16_FIELD_PHOTOS_2026-11-25.md`, `source/Mission_Specs_271391.pdf`; target R-P01 (≥ 95 %) in `01_REQUIREMENTS.md`.
- Settings in `pi/config.yaml`; no secrets in git (use environment variables, like the old app's `ROBOT_PI_TOKEN`).
