---
name: meter-ocr
description: Reading autoDrommate's water and electric meters on the Pi 5 with the Brio camera and local PaddleOCR (PP-OCRv5 mobile, CPU), including rotated water-meter labels and 4-digit picking, then sending values to the dashboard. Use when writing, tuning or testing the meter-reading code.
---

# autoDrommate meter OCR (Pi 5, local)

> **Joo 2026-12-02:** the Pi system is being rebuilt from scratch except the web (`pi/GUN_TASK.md`). Whether OCR is rewritten or keeps PaddleOCR is **not decided** — ask Joo before using the advice below.

## Old robot's working code (PaddleOCR)
- In the repo `reference/old_robot/ocr/`: `app_paddle_baseline.py` (full Pi app), `ocr_fix_read_four_digits.py`, explanation `อธิบาย_PaddleOCR.md`. Read the explanation first; it lists every tuned parameter and why.
- Known-good settings there: `PP-OCRv5_mobile_det` + `PP-OCRv5_mobile_rec`, `lang=en`, CPU 4 threads, document orientation/unwarp/textline modules OFF, `text_det_limit_side_len=640`, `text_det_box_thresh=0.30`. Change a value only with a test that shows it helps.
- OCR runs **locally on the Pi**. Do not use cloud OCR APIs or skills that need an access token (images must not leave the robot; the field may have no internet).

## What is different on the new robot (check the docs before coding)
- Targets and geometry: `source/Mission_Specs_271391.pdf`, `16_FIELD_PHOTOS_2026-11-25.md`, camera angles `12_FOV_CHECK.md`, stop sequence `20_SOFTWARE_AGV_PLAN.md` §4 (METER_STOP).
- 3 water meters (dial faces the ceiling, label rotated randomly) + 3 electric meters on the wall. Water: rotate/deskew before picking digits (old code has `_estimate_tilt` / `_straighten_items`; extend to any angle, e.g. try 0/90/180/270 and keep the best-scoring 4-digit run).
- Capture is decoupled from OCR: take 3 sharp frames at each stop, continue the mission, OCR in a background thread (20 §4 "OCR ทำทีหลัง").
- Glossy floor / reflections: reject blurred frames (variance of Laplacian) and saturated ROIs before OCR.

## Output contract
For each meter: `{meter_id, type: water|electric, value: "dddd", confidence, image_path, timestamp}`; if no confident 4-digit read, send `value: null` with the best guess in a separate field — never invent digits. The dashboard (Gun) receives the 6 values at FINISH.

## Testing
Build a small labelled image set from the real field (several lights/angles), report per-digit and per-meter accuracy against R-P01 in `01_REQUIREMENTS.md` (≥ 95 % of reads correct, 20 tests per meter type), and log timings on the Pi 5. Record results with the hardware-validation log template.
