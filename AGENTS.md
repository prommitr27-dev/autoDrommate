# AGENTS.md — rules for any AI assistant (Codex, Copilot, Cursor, Gemini, ChatGPT, Claude …)

Project: autoDrommate robot (course 271391). Read this before you change anything.

## 0. First: ask who you are working for (Joo 2026-12-02)
Before you read, plan or change anything, ask the user — **"คุณคือใคร: กัน, โจ หรือ ซี?"** — and do not guess from the machine, account or Git name.

| Answer | Person | Your scope |
|---|---|---|
| **กัน** (Gun, ศิภูริช) | web on the Pi | edit only `pi/`. **Current task: [`pi/GUN_TASK.md`](pi/GUN_TASK.md) — the web only, continued from `pi/dormmate_web_legacy/`: plain page that reads data from the robot, Start button, which meter the robot is at.** Tell Gun this first. |
| **โจ** (Joo, เปี่ยมโชค) | owner: design, CAD, print, wiring, docs, Gantt, notebook; **meter OCR + YOLO** (2026-12-02) | everything outside `firmware/` and `pi/` (those only if Joo says so in words) |
| **ซี** (Sea) | ESP32 firmware (Arduino) | edit only `firmware/` |

Anyone else → read-only, tell them to ask Joo.

For status checks, resuming work, and handoffs, follow [autodrommate-system](.claude/skills/autodrommate-system/SKILL.md). Check recent decisions and actual results before using a plan to decide what comes next.

## Automatic documentation updates (Joo, 2026-12-21)
Joo authorizes updating relevant project documents whenever authorized work finishes or Joo provides a new result, without asking for a separate documentation instruction. Before the final reply, record the result and next action using the wrap-up workflow in `autodrommate-system`; update Notebook, Gantt, Drawing/BOM, or test logs only where the evidence affects them. The active task chat can make these related updates within Joo's ownership scope; separate document chats do not require Joo to repeat the same result. This authorization does not start background work or automatically wake other chats.
Preserve another chat's edits and do not write the same file concurrently. If a required document is being edited elsewhere, complete unaffected updates and explicitly report the remaining update. Never invent test outcomes, dates, percentages, or milestone completion to make documents look complete.

## Who owns which folder
| Folder | Owner | What lives there |
|---|---|---|
| `firmware/` | **Sea** | ESP32 code (Arduino): motors, encoders, PID, sensors, safety, Pi link |
| `pi/` | **Gun** (web) · **Joo** (OCR + YOLO + rest of Pi) | Raspberry Pi 5 code (Python): web, OCR, camera AI; mission FSM / ESP32 link = Joo for now |
| everything else (`engineering_project/`, `cad/`, `docs/`, `course_deliverables/`, `assets/`, `reference/`, `.claude/`, root files) | **Joo** (+ Claude working for Joo) | design, calculations, CAD, wiring, Gantt, notebook, reports |

## Rules
1. **Only edit files inside the folder of the person you are working for.** Everything else is read-only for you.
2. Need a change outside your folder (pin map, protocol, a doc value)? Write it in your folder's `REQUESTS.md` (what, why, source) and tell Joo. Do not edit the other folder yourself.
3. Read the design before coding — it is the source of truth: `engineering_project/FACTS.md` (current values), `19_PINMAP_AGV.md` (pins, I2C), `20_SOFTWARE_AGV_PLAN.md` (ESP32/Pi split, frame format, state machine, safety G1–G6), `22_WIRING_GUIDE.md`. Never invent hardware values.
4. The Pi↔ESP32 frame (doc 20 §2) is shared by Sea and Gun: change it only when both agree, then ask Joo to update doc 20.
5. Git: work on your own branch (`sea/<topic>` or `gun/<topic>`), `git pull --rebase` before you push, open a Pull Request to `main`. Never force-push `main`, never delete other people's files, never commit secrets (`.env`, tokens, Wi-Fi passwords).
6. Values (thresholds, timeouts, gains) go in one config file: `firmware/autodrommate_esp32/config.h` or `pi/config.yaml`, each with a comment saying where the number comes from.
