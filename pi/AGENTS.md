# pi/ — Gun's folder (Raspberry Pi 5, Python)

AI assistants: edit only inside `pi/`. Read `../AGENTS.md` first.

- What the Pi must do: `engineering_project/20_SOFTWARE_AGV_PLAN.md` (§1 split, §2 frame, §4 state machine, §8 safety: kill motor EN via GPIO17 if the ESP32 is silent > 300 ms, FAULT does not self-recover, CSV log per run).
- Meter OCR: start from `reference/old_robot/ocr/` (working PaddleOCR app + explanation) and `.claude/skills/meter-ocr/SKILL.md`. OCR runs locally on the Pi — no cloud OCR.
- Field and meters: `engineering_project/16_FIELD_PHOTOS_2026-11-25.md`, `source/Mission_Specs_271391.pdf`; target R-P01 (≥ 95 %) in `01_REQUIREMENTS.md`.
- Settings in `pi/config.yaml`; no secrets in git (use environment variables, like the old app's `ROBOT_PI_TOKEN`).
