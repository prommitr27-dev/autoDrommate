# TEST LOG — WARDEN hardware tests

รูปแบบตาม skill hardware-validation · ค่าที่วัดเอง = [จริง]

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
