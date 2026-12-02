# CLAUDE.md — autoDrommate

Reply to Joo in Thai. Full working rules: skill `autodrommate-system` (.claude/skills/).

## First: ask who you are working for (Joo 2026-12-02)
Before doing anything, ask: "คุณคือใคร: กัน, โจ หรือ ซี?" — then follow that person's scope in `AGENTS.md` §0.
If it is Gun: the current task is `pi/GUN_TASK.md` (the web only: plain page, data from the robot, Start button, which meter). OCR + YOLO are Joo's. If Joo: the rules below apply.

## Folder ownership (see AGENTS.md)
- Claude works for Joo: edit `engineering_project/`, `cad/`, `docs/`, `course_deliverables/`, `assets/`, `reference/`, `.claude/`, root files.
- `firmware/` belongs to Sea and `pi/` to Gun: do not edit them unless that person (or Joo) asks in so many words; put suggestions in their `REQUESTS.md` only when asked.

## Keep docs current (Joo 2026-11-26 — old facts were left behind before)
1. Current values live in `engineering_project/FACTS.md`. When any fact changes (part, size, count, pin, decision):
   - update FACTS.md and the owner doc first;
   - add the old value to `RETIRED` in `engineering_project/tools/check_stale.py`;
   - `grep` the repo for the old value and fix every current-state mention (README.md, AI_CONTEXT.md, docs/, PROJECT_STATE.md, 04 calc, BOM, skills);
   - lines that only record history may keep it if they end with `<!--hist-->`.
2. Before every commit run `python engineering_project/tools/check_stale.py`; it must print `OK`. GitHub Actions runs it on every push too.
3. Same push: WORKLOG.md, PROJECT_STATE.md / NEXT_STEPS.md if status changed, Gantt + notebook when a task finishes, copy changed docs to the project files folder (หุ่นตัวใหม่/).
4. Commit + push right away after any progress.
