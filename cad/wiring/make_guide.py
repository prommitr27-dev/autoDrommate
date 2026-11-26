"""สร้าง engineering_project/22_WIRING_GUIDE.md จาก wiring_v1.py"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import wiring_v1 as w
cid = {c['id']: c for c in w.C}
STEPS = [
    ('ขั้น 1 — เตรียม power board (บนโต๊ะ ยังไม่ต่อแบต)', [], '''
แผ่นปรุ 50 x 30 ยึดบนชั้นบนหลัง (Deck_Rear) ด้วยน็อต M3 x 2 รู ที่ (154,176) และ (196,154) บนแผ่นมี:
- **ขั้วสกรู 9 ช่อง**: BUS+ IN · BUS+ OUT ×2 (ไป buck, ไป E-stop) · MOT+ IN (กลับจาก E-stop) · MOT+ OUT · GND ×3 · EN
- **ตัวแบ่งแรงดันแบต**: BUS+ ─ 30 kΩ ─┬─ 10 kΩ ─ GND → จุดกลางไป GPIO36 (12.6 V → 3.15 V)
- **ตัวแบ่งอ่าน E-stop**: MOT+ ─ 30 kΩ ─┬─ 10 kΩ ─ GND → จุดกลางไป GPIO39 (กด E-stop = 0 V)
- **EN**: เส้น EN ─ 10 kΩ ─ GND (ปิดเป็นค่าเริ่มต้น) · NPN 2N3904: C → เส้น EN, E → GND, B ← 10 kΩ ← Pi GPIO17
'''),
    ('ขั้น 2 — สายแบต สวิตช์ ฟิวส์ ปุ่มฉุกเฉิน', ['P1', 'P2', 'P3', 'P4', 'P5'], ''),
    ('ขั้น 3 — ท่อไฟไปโซน buck', ['P6', 'P6a', 'P6b', 'P6c', 'P6d'], '''
**ก่อนต่อขาออกของ buck ทุกตัว**: เสียบแบต เปิด KCD4 แล้ววัดแรงดันขาออกทีละตัวด้วยมิเตอร์
- ปรับได้ (หมุนตัวต้านทานปรับค่า): XL4005 = **6.0 V** · Mini360 = **5.0 V**
- MINI560 รุ่น 5V5A เป็นแบบแรงดันคงที่ [สเปก ผู้ขาย] → แค่วัดว่าได้ ~5.0 V ทั้ง 2 ตัว
- XL4005 กับ MINI560 servo จะยังไม่มีไฟจนกว่าเส้น EN จะ HIGH → ตอนตั้งค่า ให้จั๊มเปอร์ EN ไป 3.3–5 V ชั่วคราว แล้วถอดออก
'''),
    ('ขั้น 4 — ราง 5 V', ['V1', 'V2', 'V3', 'V4'], ''),
    ('ขั้น 5 — ราง 6 V และมอเตอร์', ['M1', 'M2', 'M3', 'M4', 'M5'], ''),
    ('ขั้น 6 — สัญญาณจาก ESP32', ['S1', 'S2', 'S3', 'S4', 'S5', 'S6'], ''),
    ('ขั้น 7 — เซนเซอร์', ['E1', 'E2', 'E3', 'T1', 'T1i', 'T2', 'T2i', 'T3', 'T4'], ''),
    ('ขั้น 8 — USB และสายเซอร์โว', ['U1', 'U2', 'U3'], ''),
]
used = {i for _, ids, _ in STEPS for i in ids}
assert used == set(cid), set(cid) ^ used
L = ['# 22 คู่มือต่อสายไฟ autoDrommate (v1, 2026-11-25)', '',
     'สร้างอัตโนมัติจาก `cad/wiring/wiring_v1.py` (ไฟล์เดียวกับที่วาดสายลง Fusion job 129) — **แก้ที่ไฟล์นั้น แล้วรัน `make_guide.py` / `make_job.py` ใหม่**',
     '> **ผังวงจร (ขาไหนต่อขาไหน): [wiring/schematic_v1.pdf](wiring/schematic_v1.pdf)** สร้างจาก `cad/wiring/schematic_v1.py` · เปิดใน Fusion Electronics: `SCRIPT cad/wiring/autoDrommate_schematic_v1.scr` · คู่มือนี้บอก *เส้นทางเดินสายในตัวหุ่น*',
     'อ้างอิง: 05 (ไฟ), 13 (ช่องร้อยสาย/ขั้วต่อ), 19 (ขา ESP32) · รูปใน Fusion: `engineering_project/renders/2026-11-25_wiring_v1/`', '',
     '## อ่านก่อนต่อ (กฎ 5 ข้อ)',
     '1. **ถอดแบตทุกครั้งที่ต่อ/แก้สาย** เสียบแบตเฉพาะตอนวัดแรงดัน',
     '2. **GND ทุกบอร์ดต้องถึงกัน** (จุดรวมที่ power board)',
     '3. **ขา GPIO ของ ESP32 รับได้ 3.3 V เท่านั้น** ห้ามเอา 5 V หรือแบตเข้าขาใด (ยกเว้น 5V/VIN)',
     '4. **ตั้งแรงดัน buck ก่อนต่อโหลด** (ขั้น 3)',
     '5. สายมอเตอร์ (เหลือง/แดง/ดำ 20 AWG) เดินซีกซ้ายของ W1 แยกจากสาย I2C/encoder ซีกขวา รัดด้วยสายรัดที่จุดยึด T1–T4 [13]', '',
     '## สีในแบบ 3D', '| สี | ระบบ |', '|---|---|']
for g, (th, rgb) in w.GROUPS.items():
    L.append('| <span style="color:rgb%s">■</span> %s | %s |' % (str(rgb), g, th))
L += ['', '## ผังไฟ (ทางเดินของไฟจากแบต)', '```',
      'แบต 3S 5200 ─XT60─┬─(+) ฟิวส์ 10 A ─ สวิตช์ KCD4 ─ BUS+ (power board)',
      '                  │                                 ├─► MINI560 #1 → 5.0 V → Pi 5 (USB-C) → Brio, ESP32 (USB ข้อมูล)',
      '                  │                                 ├─► Mini360    → 5.0 V → ESP32 VIN (→ 3V3 เลี้ยงเซนเซอร์) + พัดลม',
      '                  │                                 └─► ปุ่ม E-stop (NC) ─ MOT+',
      '                  │                                                 ├─► XL4005    → 6.0 V → MDD3A → ล้อซ้าย/ขวา',
      '                  │                                                 │                    └─► โมดูล MOSFET → มอเตอร์แปรง N20',
      '                  │                                                 └─► MINI560 #2 → 5.0 V → PCA9685 (V+) → MG996R Pan/Tilt',
      '                  └─(−) GND รวม (power board) ── GND ของทุกบอร์ด',
      'กด E-stop: ล้อ แปรง เซอร์โว ดับทันที · Pi + ESP32 ยังเปิด (ไม่ต้องบูตใหม่) · ESP32 รู้ผ่าน GPIO39',
      'ESP32 GPIO12 = LOW (หรือ Pi GPIO17 = HIGH) → EN ของ XL4005 + MINI560 #2 ปิด = หยุดด้วยซอฟต์แวร์', '```', '']
n = 0
for title, ids, txt in STEPS:
    L.append('## ' + title)
    if txt:
        L.append(txt.strip())
        L.append('')
    for i in ids:
        c = cid[i]
        L.append('### %s — %s' % (c['id'], c['name']))
        L.append('ขั้วต่อ: %s' % c['conn'])
        L.append('')
        L.append('| ☐ | แกนสาย (สีที่แนะนำ) | ขนาด | จาก | ไป |')
        L.append('|---|---|---|---|---|')
        for (col, awg, a, b) in c['cores']:
            n += 1
            L.append('| ☐ | %s | %s | %s | %s |' % (col, ('%d AWG' % awg) if awg else '—', a, b))
        if c['note']:
            L.append('')
            L.append('> ' + c['note'])
        L.append('')
L += ['## ตรวจหลังต่อเสร็จ (ก่อนเปิดใช้)',
      '1. ถอดแบต วัดความต้านทาน BUS+ กับ GND ต้องไม่ใช่ 0 Ω (ไม่ช็อต)',
      '2. เสียบแบต เปิด KCD4: Pi กับ ESP32 ติด, ล้อ/เซอร์โวยังนิ่ง (EN ยัง LOW)',
      '3. อัปโหลดโปรแกรมทดสอบ: ไฟสถานะเขียว → ESP32 สั่ง EN HIGH → กด E-stop แล้ว GPIO39 ต้องอ่านได้ 0',
      '4. สแกน I2C ต้องเจอ 0x28 (IMU) + 0x29/0x30/0x31/0x32 (ToF 4 ตัว)',
      '5. หมุนล้อด้วยมือ encoder ต้องนับขึ้น/ลง; ยกล้อลอยแล้วสั่งหมุนช้า ๆ เช็กทิศ', '',
      '## ของที่ต้องเพิ่มในรายการซื้อ (จากผังนี้)',
      '- แผ่นปรุ 50 x 30 + ขั้วสกรู 5 mm 9 ช่อง · R 30 kΩ x2, 10 kΩ x4 · NPN 2N3904 x1',
      '- โมดูล MOSFET ทางเดียว (เช่นแบบ D4184/AOD4184 [สมมติ รุ่น]) + ไดโอด 1N4007',
      '- ขั้ว XT30 1 คู่ (สาย E-stop), ขั้วเสียบ 6.3 mm 2 ตัว (KCD4), JST-XH 2/4/5 ขา, สาย Dupont',
      '- สาย 16 AWG แดง/ดำ, 18–20 AWG แดง/ดำ/เหลือง/ส้ม, สายสัญญาณ 26 AWG หลายสี, ท่อหด',
      '- สาย USB-C ตัดปลาย (pigtail) 1 เส้น, USB data-only สั้น 0.3 m 1 เส้น, USB-C→A งอฉาก 0.5 m 1 เส้น', '',
      'รวม %d สาย / %d แกน' % (len(w.C), n)]
p = os.path.join(os.path.dirname(__file__), '..', '..', 'engineering_project', '22_WIRING_GUIDE.md')
open(p, 'w', encoding='utf-8').write('\n'.join(L) + '\n')
print(os.path.normpath(p), n)
