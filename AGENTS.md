# AGENTS.md — rules for any AI assistant (Codex, Copilot, Cursor, Gemini, ChatGPT, Claude …)

Project: autoDrommate robot (course 271391). Read this before you change anything.

## Who owns which folder
| Folder | Owner | What lives there |
|---|---|---|
| `firmware/` | **Sea** | ESP32 code (Arduino): motors, encoders, PID, sensors, safety, Pi link |
| `pi/` | **Gun** | Raspberry Pi 5 code (Python): mission FSM, camera, OCR, dashboard, logs |
| everything else (`engineering_project/`, `cad/`, `docs/`, `course_deliverables/`, `assets/`, `reference/`, `.claude/`, root files) | **Joo** (+ Claude working for Joo) | design, calculations, CAD, wiring, Gantt, notebook, reports |

## Rules
1. **Only edit files inside the folder of the person you are working for.** Everything else is read-only for you.
2. Need a change outside your folder (pin map, protocol, a doc value)? Write it in your folder's `REQUESTS.md` (what, why, source) and tell Joo. Do not edit the other folder yourself.
3. Read the design before coding — it is the source of truth: `engineering_project/FACTS.md` (current values), `19_PINMAP_AGV.md` (pins, I2C), `20_SOFTWARE_AGV_PLAN.md` (ESP32/Pi split, frame format, state machine, safety G1–G6), `22_WIRING_GUIDE.md`. Never invent hardware values.
4. The Pi↔ESP32 frame (doc 20 §2) is shared by Sea and Gun: change it only when both agree, then ask Joo to update doc 20.
5. Git: work on your own branch (`sea/<topic>` or `gun/<topic>`), `git pull --rebase` before you push, open a Pull Request to `main`. Never force-push `main`, never delete other people's files, never commit secrets (`.env`, tokens, Wi-Fi passwords).
6. Values (thresholds, timeouts, gains) go in one config file: `firmware/autodrommate_esp32/config.h` or `pi/config.yaml`, each with a comment saying where the number comes from.
