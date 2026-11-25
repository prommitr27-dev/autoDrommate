# firmware — ESP32 (Sea)

Planned layout (Arduino IDE needs the sketch folder and .ino to share a name):
```
firmware/
  autodrommate_esp32/
    autodrommate_esp32.ino   # setup/loop, FSM of safety flags
    config.h                 # every threshold/timeout/gain + its source
    ...                      # motors, encoders, sensors, link (one file each)
  REQUESTS.md                # changes Sea needs outside this folder
```
Rules for people and AI tools: `../AGENTS.md`, `AGENTS.md`.
