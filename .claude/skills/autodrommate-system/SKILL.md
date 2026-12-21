---
name: autodrommate-system
description: Project rules and source documents for autoDrommate. Use for status checks, resuming work across chats or machines, recording progress, and design, firmware, wiring, CAD, calculations, documents, Gantt, or notebook work in this repo.
---

# autoDrommate — system map and working rules

Autonomous sweeper + meter reader (course 271391). Team: Joo (CAD, print, assembly, drawings), Sea (ESP32 firmware / navigation), Gun (web only, `pi/GUN_TASK.md`); meter OCR + YOLO = Joo (2026-12-02). Reply to Joo in Thai.

## 0. Resume work and check status

1. Inspect the current branch, HEAD, and working tree. Compare with GitHub `main` when available and consult the relevant status entries from both if they differ. If GitHub is unavailable, state which local revision you checked. Preserve existing edits during a status check.
2. Read the latest dated entries in `engineering_project/PROJECT_STATE.md`, `NEXT_STEPS.md`, and the relevant part of `WORKLOG.md`. Reconcile them with Joo's latest update and use supporting files, test logs, or CAD job results to verify claims when needed.
3. When asked what was previously proposed or agreed, check the relevant previous chat if accessible. A plan records intended order. Use dated decisions, user reports, and test results to establish what was agreed, attempted, or verified. Keep tentative reports tentative and say when the earlier decision cannot be verified.
4. Identify the next unblocked action and the prerequisite for each blocked task. Check for evidence of completion before suggesting a task again.

## 1. Never guess — read the doc that owns the fact
Docs in `engineering_project/` are the source of truth. If two docs disagree, the newer doc that says it replaces the other wins (e.g. 22 replaces 05 for wiring, 19 replaces 05 §3/§7.1 for pins). If a fact is in no doc, look up the datasheet; if still unknown, ask Joo (one topic at a time).

| Topic | Owner doc |
|---|---|
| Mission, field rules, scoring | `00_BRIEF.md`, `01_REQUIREMENTS.md`, `source/Mission_Specs_271391.pdf`, `16_FIELD_PHOTOS_2026-11-25.md` |
| Component choice + calculations | `04_CALC_COMPONENTS.md` |
| Sensor set (no LiDAR) | `18_SENSORS_AGV_2026-11-25.md` |
| ESP32 pin map, I2C addresses | `19_PINMAP_AGV.md` |
| Software split, Pi↔ESP32 protocol, FSM, test order | `20_SOFTWARE_AGV_PLAN.md` |
| Power rails, fuse, E-stop, EN kill | `22_WIRING_GUIDE.md` (05 for older calc) |
| Battery + deck raise | `17_BATTERY_5200_RAISE.md` |
| Shopping / owned parts | `SHOPPING_LIST.md`, `10_BOM_PRINT_LIST.md` |
| Current status, open items | `PROJECT_STATE.md`, `NEXT_STEPS.md`, `QUESTIONS_*.md` |
| Schematic | `cad/wiring/schematic_v1.py` → `engineering_project/wiring/schematic_v1.*` |

## 2. Fixed architecture (change only with Joo's OK)
- ESP32-WROOM-32 DevKit, **Arduino framework** (Joo 2026-11-25). Real-time only: wheel PID from PCNT encoders, accel limit, ToF/IR safety stop, 200 ms Pi watchdog, BNO055 (IMU mode) read, PCA9685 servos over I2C.
- Raspberry Pi 5 (Python): mission FSM, pose estimate, Brio camera (tape look-ahead + meters), PaddleOCR, dashboard, logging.
- Link: USB serial, binary frame + CRC8 + seq, 50 Hz both ways (20 §2). Safety decisions stay on the ESP32.
- **No ROS, no SLAM, no LiDAR.** Do not pull in ROS/Nav2/behavior-tree frameworks; a plain switch-case FSM is the design.

## 3. Engineering rules
- Every value labelled **[จริง]** measured, **[สเปก]** datasheet/seller, **[สมมติ]** assumption (also [คำนวณ], [ต้องทดสอบ], [รอ Joo]). Show the calculation.
- No over-engineering: cheapest option that meets the requirement; reuse owned parts first.
- Standard board/part dimensions and hole spacing: look up datasheets first, ask Joo only what can't be found.

## 4. CAD rules (Fusion via ClaudeBridge)
- Push a job to `cad/bridge/jobs/NNN_name.py`; the PC with Fusion pulls and runs it; results return in `cad/bridge/results/` (see `cad/bridge/README.md`). Next job number = highest existing + 1.
- Every part must be makeable. Printed parts blue, stand-ins orange; every dummy body named with what it is.
- M3 clearance 3.2 mm; fasten with bolt + nut or heat-set insert, never self-tap. PETG; parts fit the 200 x 200 x 200 mm design envelope. Current selected printer profile/actual bed constraints: FACTS and doc 14 (Adventurer 5M Pro profile seen 2026-12-17).
- Fusion CG is unusable → use `engineering_project/tools/cg_*.py`. STEP to SolidWorks only for drawings.

## 5. Wrap up and record progress
Joo's standing authorization (2026-12-21): perform the relevant documentation updates as part of finishing each authorized task or recording a new field report, without a separate request or confirmation. Do this before the final reply; report which records changed and any update blocked by concurrent edits. Update affected records only, not every document for every minor action. Document-focused chats are available for dedicated work, but the active task chat remains responsible for its handoff and can update related documents in Joo's scope. No background execution or cross-chat message delivery is implied.
0. If a fact changed: update `engineering_project/FACTS.md`, add the old value to `tools/check_stale.py` RETIRED, fix every hit, and run `python engineering_project/tools/check_stale.py` until it prints OK (see CLAUDE.md).
1. When new work or field information changes project status, record the date, affected item, revision if known, evidence, and pending verification in `WORKLOG.md`. Update `PROJECT_STATE.md` with the current outcome and `NEXT_STEPS.md` with the next action and any blocker. Use these existing files for the handoff.
2. When progress affects the Gantt or the notebook, update `plan/build_gantt.py` (PROGRESS/ACTUAL and rebuild XLSX) and `21_ENGINEERING_NOTEBOOK_DRAFT.md` as appropriate. Keep milestones open until their completion criteria are verified.
3. Keep `04_CALC_COMPONENTS.md` in step with any component change.
4. Review the diff against the recorded evidence and follow `AGENTS.md` for ownership and Git. Report what changed, what remains uncertain, and where to resume.
