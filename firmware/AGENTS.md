# firmware/ — Sea's folder (ESP32, Arduino)

AI assistants: edit only inside `firmware/`. Read `../AGENTS.md` first.

- Board: ESP32-WROOM-32 DevKit, Arduino framework (`engineering_project/FACTS.md`).
- Pins and I2C addresses: `engineering_project/19_PINMAP_AGV.md` — do not change pins here; ask Joo via `REQUESTS.md`.
- What the ESP32 must do: `engineering_project/20_SOFTWARE_AGV_PLAN.md` §1, §2, §4 and §8:
  wheel PID 100 Hz (PCNT), accel ≤ 0.5 m/s², ToF safety (<15 cm slow, <6 cm stop), IR tape stop,
  Pi watchdog 200 ms, own task watchdog 0.5 s, binary frame + CRC8 + seq + t_ms at 50 Hz.
- Test order and log format: `.claude/skills/hardware-validation/SKILL.md` (plain Markdown, any AI can read it).
- Safety first: wheels off the ground for first motor tests, E-stop within reach.
