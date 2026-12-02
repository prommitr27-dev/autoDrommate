# pi/ — Gun's folder (Raspberry Pi 5, Python)

AI assistants: edit only inside `pi/`. Read `../AGENTS.md` first (ask the user who they are).

**Current task (Joo 2026-12-02): rebuild the whole Pi system from scratch, except the web (`dormmate_web_legacy/` is reused). Read [`GUN_TASK.md`](GUN_TASK.md) before coding.**

- What the Pi must do: `engineering_project/20_SOFTWARE_AGV_PLAN.md` (§1 split, §2 frame, §4 state machine, §8 safety: FAULT if the ESP32 is silent > 300 ms (E-stop is the only power cut), FAULT does not self-recover, CSV log per run).
- Meter OCR: **open question — rewrite, or keep PaddleOCR? Ask Joo before starting the OCR part.** Old working app for reference only: `reference/old_robot/ocr/`. OCR runs locally on the Pi — no cloud OCR.
- Field and meters: `engineering_project/16_FIELD_PHOTOS_2026-11-25.md`, `source/Mission_Specs_271391.pdf`; target R-P01 (≥ 95 %) in `01_REQUIREMENTS.md`.
- Settings in `pi/config.yaml`; no secrets in git (use environment variables, like the old app's `ROBOT_PI_TOKEN`).
