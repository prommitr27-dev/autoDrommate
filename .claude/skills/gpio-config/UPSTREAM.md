Source: https://github.com/claudius-ars/embedded-agent-skills (path embedded-agent-skills/gpio-config)
Commit: 51039fe6400b91e792ff723879a68134ceac75ff — copied unmodified 2026-11-25 (removed .claude-plugin/ and SUBMISSION_CHECKLIST.md only). License: MIT (LICENSE).
Reviewed: scripts only read a JSON input file; no network, no subprocess. Tests not run in review.
autoDrommate note: board = ESP32-WROOM-32 DevKit, framework = Arduino (Joo 2026-11-25). Project pin map = engineering_project/19_PINMAP_AGV.md (wins over generic advice).
Known upstream bug (found 2026-11-25): validate_pinmap.py needs `protocol_bus` as a string ("i2c", "gpio", "adc", "pwm"), not the int shown in SKILL.md, and must be run from inside scripts/ (imports `platforms`). Result on doc 19 pin map: valid, 0 errors, 6 warnings (I2C pull-ups, strapping 2/5/12/15) — all already handled in doc 19.
