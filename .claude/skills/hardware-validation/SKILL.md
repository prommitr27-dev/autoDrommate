---
name: hardware-validation
description: Bench and field test procedures for autoDrommate hardware (MDD3A, GA370 encoders, wheel PID, BNO055, VL53L1X ToF, TCRT5000 IR, power rails, E-stop) with pass criteria and a log template. Use when planning, running, or recording a hardware test or bring-up.
---

# autoDrommate hardware validation

Pass criteria come from the docs, not from memory: `20_SOFTWARE_AGV_PLAN.md` §5–6, `19_PINMAP_AGV.md`, `22_WIRING_GUIDE.md` (checks after wiring), `NEXT_STEPS.md` J-items, `04_CALC_COMPONENTS.md`. If a criterion is missing, propose one with its calculation and label it [สมมติ].

## Order (each step must pass before the next)
0. **Power, no loads** (22 "ตรวจหลังต่อเสร็จ"): continuity/short check, set each buck output before connecting loads, current-limited supply first, fuse in place. E-stop pressed → MOT+ and servo rail dead; EN pin LOW at boot → bucks off.
1. **MDD3A** (J5): visual → short check → current-limited supply → on-board test buttons M1A/M1B/M2A/M2B → then ESP32 PWM.
2. **Encoders** (J6): wheels in the air, rotate 10 turns, compare counts L vs R (one magnet disc is chipped). Record counts per wheel turn [จริง].
3. **Wheel PID** (20 §6.1): wheels in the air, step and ramp tests, accel limit ≤ 0.5 m/s² start; log setpoint vs measured.
4. **Straight run 2 m with IMU** (20 §6.2): measure lateral error on the real tile floor.
5. **I2C bus**: scan expects BNO055 0x28, PCA9685 0x40 (+0x70 all-call), ToF re-addressed 0x30/0x31/0x32 + one at 0x29 (19 §3). Measure total pull-up (target ~2–5 kΩ). 100 kHz; watch BNO055 clock stretching.
6. **TCRT5000** (J4, 20 §6.3): raw ADC of the module AO (module on 3V3 only) on black tape vs tile at 5 and 8 mm, several lights; threshold = midpoint; then TAPE_GUARD at 0.25 m/s — robot must not cross the tape's inner edge.
7. **Camera tape detection** on glossy tile, several lights (20 §6.4).
8. **Side ToF** finds a Ø10 cm x 5 cm water-meter mock while wall-following (20 §6.5).
9. **Full mission timed** ≤ 180 s (20 §6.6).

## Safety while testing
- Wheels off the ground for the first motor/PID runs; E-stop within reach; LiPo on a fireproof surface, stop testing below 3.5 V/cell = 10.5 V (05 §2, R-S01).
- Change wiring only with power off. Don't flash firmware with motors enabled.

## Log template (append to `engineering_project/tests/TEST_LOG.md`, create if absent)
```
## YYYY-MM-DD — <test id/name>
- Setup: hardware rev / firmware commit / battery V / floor / light
- Procedure: ...
- Result: numbers [จริง] (attach CSV/photo path)
- Pass criterion + source doc: ... → PASS / FAIL
- Next action:
```
After logging: commit + push, update WORKLOG and the Gantt ACTUAL for that task (see autodrommate-system §5).
