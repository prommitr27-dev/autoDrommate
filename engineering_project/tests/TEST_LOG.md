# TEST LOG — WARDEN hardware tests

รูปแบบตาม skill hardware-validation · ค่าที่วัดเอง = [จริง]

## 2026-12-02 — J5/J6 ผลแรก: MDD3A ขับได้ + sweep encoder (ล้อลอย) [จริง Joo 13:35]
- Setup: ESP32 Dev Module COM6, sketch encoder_bench (50fe43d), COUNTS_PER_REV = 937 (ค่าสเปก ยังไม่ได้วัดหมุนมือ → rpm ยังเป็นค่าประมาณ)
- MDD3A: สั่งจาก ESP32 แล้วมอเตอร์หมุนทั้ง 2 ล้อ → J5 ผ่านส่วนขับ ✓
- encoder ทั้ง 2 ตัวนับได้, bad = 0 ทุก duty (P6 ✓), ripple ≤ 1.0 % ทั้ง 2 ล้อ (P7 ✓)
- ค่าขวาเป็นลบหลัง invertR=true → ขวานับ + ตามธรรมชาติตอนสั่ง f; ต้องดูทิศล้อจริง (P5 ค้าง)

| duty % | rpm L | rpm R | ripple L % | ripple R % | bad L/R |
|---|---|---|---|---|---|
| 30 | 49.9 | -64.6 | 1.0 | 0.4 | 0/0 |
| 50 | 105.6 | -118.7 | 0.6 | 0.3 | 0/0 |
| 80 | 191.9 | -204.8 | 0.6 | 0.3 | 0/0 |
| 100 | 252.4 | -265.9 | 0.3 | 0.4 | 0/0 |

- ขวาเร็วกว่าซ้าย 29 % ที่ 30 %, 5.4 % ที่ 100 % [คำนวณ] → ปกติของมอเตอร์ open-loop (แรงเสียดทานต่างกันเด่นที่รอบต่ำ) PID ชดเชย
- Next: หมุนมือ 10 รอบหา counts/rev จริง (P2–P4), เช็กทิศล้อจริง (P5), ระบุตัวจานบิ่น

## 2026-12-?? — J6 encoder GA370 x2 (ล้อลอย)
- Setup: ESP32 DevKit + sketch `tests/encoder_bench` commit ____ · encoder VCC 3.3 V · MDD3A ไฟ ___ V จาก ____ · มอเตอร์ตัวจานบิ่น = ล้อ ซ้าย / ขวา (วงไว้)
- R 10 kΩ ดึงขึ้นที่ GPIO34/35: ต้องใส่ / ไม่ต้อง
- Procedure: ตาม `tests/encoder_bench/README.md` ขั้น 2–7

| ข้อ | ซ้าย | ขวา |
|---|---|---|
| P1 A/B เปลี่ยน 0↔1 | | |
| หมุนมือ 10 รอบ ครั้งที่ 1 (นับ) | | |
| ครั้งที่ 2 | | |
| ครั้งที่ 3 | | |
| เฉลี่ยนับ/รอบล้อ | | |
| P4 ไป 10 กลับ 10 เหลือ (นับ) | | |
| P5 สั่ง f: ล้อไปหน้า? นับ +? | | |
| sweep 30 %: rpm / ripple % / bad | | |
| sweep 50 % | | |
| sweep 80 % | | |
| sweep 100 % | | |

- Pass criterion + source: P1–P8 ใน `tests/encoder_bench/README.md` [สมมติ จากการคำนวณในนั้น] → PASS / FAIL
- Next action:
