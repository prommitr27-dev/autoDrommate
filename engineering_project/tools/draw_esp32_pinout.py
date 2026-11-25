"""ผังต่อสายเข้า ESP32 (ตาม 19_PINMAP_AGV.md) → wiring/esp32_pinout_v1.svg"""
import os
W, H = 1700, 1180
out = []
F = "font-family='Loma, Noto Sans Thai, sans-serif'"
def t(x, y, s, size=17, w='normal', anchor='start', fill='#111'):
    out.append(f"<text x='{x}' y='{y}' {F} font-size='{size}' font-weight='{w}' text-anchor='{anchor}' fill='{fill}'>{s}</text>")
def r(x, y, w, h, fill, stroke='#333', rx=8):
    out.append(f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='{rx}' fill='{fill}' stroke='{stroke}' stroke-width='2'/>")
def l(x1, y1, x2, y2, c, mx, wd=2.5):
    out.append(f"<polyline points='{x1},{y1} {mx},{y1} {mx},{y2} {x2},{y2}' fill='none' stroke='{c}' stroke-width='{wd}'/>")

# ESP32
EX, EY, EW, EH = 700, 120, 300, 980
r(EX, EY, EW, EH, '#1f3a5f', '#0d1f33', 14)
t(EX+EW/2, EY+40, 'ESP32 DevKit', 26, 'bold', 'middle', '#fff')
t(EX+EW/2, EY+68, '(WROOM-32)', 17, 'normal', 'middle', '#cfe0f5')
pins_left, pins_right = {}, {}
def pin(side, gp, y):
    x = EX if side == 'L' else EX+EW
    out.append(f"<circle cx='{x}' cy='{y}' r='6' fill='#ffd34d' stroke='#333'/>")
    t(x+14 if side == 'L' else x-14, y+6, f'GPIO{gp}', 16, 'bold', 'start' if side == 'L' else 'end', '#fff')
    (pins_left if side == 'L' else pins_right)[gp] = (x, y)

LEFT = [  # (หัวกลุ่ม, สี, [(gpio, ป้าย)], หมายเหตุ)
    ('MDD3A (บอร์ดเดียว ขับ 2 ล้อ)', '#d9534f', [(16, 'M1A ล้อซ้าย'), (17, 'M1B ล้อซ้าย'), (18, 'M2A ล้อขวา'), (19, 'M2B ล้อขวา')], 'ไฟมอเตอร์ 6 V จาก XL4005 · GND ร่วม'),
    ('Encoder ล้อซ้าย', '#8e44ad', [(34, 'A'), (35, 'B')], 'ไฟ 3.3 V · ถ้าเป็น open-collector ใส่ R 10k ดึงขึ้น 3.3 V'),
    ('Encoder ล้อขวา', '#8e44ad', [(25, 'A'), (26, 'B')], 'ไฟ 3.3 V'),
    ('MOSFET มอเตอร์แปรง', '#e67e22', [(4, 'Gate (PWM)')], 'ไดโอดคร่อมมอเตอร์ · ไฟจากราง 6 V'),
    ('เซอร์โว Pan-Tilt (MG996R)', '#16a085', [(13, 'Pan สัญญาณ'), (27, 'Tilt สัญญาณ')], 'ไฟ 5 V จาก MINI560 servo · GND ร่วม'),
]
RIGHT = [
    ('สาย I2C (ต่อพ่วงขนานทุกตัว)', '#2980b9', [(21, 'SDA'), (22, 'SCL')], 'ToF หน้าซ้าย · ToF หน้าขวา · ToF ข้างซ้าย · ToF ข้างขวา · IMU BNO055 — ไฟ 3.3 V + GND ทุกตัว'),
    ('XSHUT ตั้งแอดเดรส ToF', '#2980b9', [(23, 'ToF หน้าซ้าย'), (14, 'ToF หน้าขวา'), (5, 'ToF ข้างซ้าย')], 'ToF ข้างขวาไม่ต้องต่อ XSHUT (คงแอดเดรส 0x29)'),
    ('IR TCRT5000 (มุมหน้า)', '#7f8c8d', [(32, 'IR ซ้าย'), (33, 'IR ขวา')], 'LED: 3.3V─220Ω─LED─GND · ตัวรับ: 3.3V─10k─(ขา ADC)─C─E─GND'),
    ('วัดแรงดันแบต', '#c0392b', [(36, 'ADC')], 'แบต+ ─30k─┬─10k─GND (12.6 V → 3.15 V)'),
    ('ปุ่ม E-stop (อ่านสถานะ)', '#c0392b', [(39, 'อินพุต')], 'ใส่ R ดึงเอง (ขานี้ไม่มี pull-up ในตัว)'),
    ('EN ของ XL4005 + MINI560 servo', '#c0392b', [(12, 'HIGH = มีไฟ')], 'R ดึงลง GND → บูตแล้วมอเตอร์ยังไม่มีไฟจนโปรแกรมพร้อม'),
    ('ไฟสถานะ LED 2 สี (บนฝาท้าย)', '#27ae60', [(2, 'เขียว'), (15, 'แดง')], 'ขา─150Ω─LED─GND (ขาร่วมแคโทด)'),
]
def place(groups, side):
    y = EY + 110
    gy = 40
    for (title, col, pins, note) in groups:
        n = len(pins)
        notes = note.split(' — ')
        bh = 46 + 30*n + 22*len(notes) + 6
        bx = 30 if side == 'L' else EX+EW+120
        bw = 560
        r(bx, gy+y-EY-110+60, bw, bh, '#fff', col)
        by = gy+y-EY-110+60
        t(bx+14, by+28, title, 18, 'bold', 'start', col)
        for i, (gp, lab) in enumerate(pins):
            py = by + 58 + 30*i
            px = bx+bw if side == 'L' else bx
            out.append(f"<circle cx='{px}' cy='{py}' r='5' fill='{col}'/>")
            t(px-14 if side == 'L' else px+14, py+6, lab, 16, 'normal', 'end' if side == 'L' else 'start')
            ey = EY + 100 + len(pins_left if side == 'L' else pins_right)*(860/24)
            k = len(pins_left if side == 'L' else pins_right)
            pin(side, gp, ey)
            mx = (EX - 14 - 7*k) if side == 'L' else (EX + EW + 14 + 6.5*k)
            l(px, py, EX if side == 'L' else EX+EW, ey, col, mx)
        for j, nt in enumerate(notes):
            t(bx+14, by+46+30*n+16+22*j, nt, 14, 'normal', 'start', '#555')
        gy += bh + 18
place(LEFT, 'L'); place(RIGHT, 'R')
# ไฟเลี้ยง
t(EX+EW/2, EY+EH-60, 'ไฟเข้า 5 V จาก Mini360', 16, 'normal', 'middle', '#fff')
t(EX+EW/2, EY+EH-36, 'ขา 3V3 → เลี้ยงเซนเซอร์ทุกตัว', 16, 'normal', 'middle', '#fff')
t(EX+EW/2, EY+EH-12, 'GND ร่วมทุกบอร์ด', 16, 'normal', 'middle', '#fff')
t(30, 50, 'ผังต่อสายเข้า ESP32 — autoDrommate (ตาม 19_PINMAP_AGV.md, 2026-11-25)', 28, 'bold')
t(30, 82, 'ใช้ครบ 23 ขา · USB ไปหา Pi 5 (ตัดเส้น 5 V) · ขาว่างเหลือ 0 ขา → เพิ่มอุปกรณ์: พ่วง I2C / ขา Pi / PCF8574', 17, 'normal', 'start', '#444')
svg = f"<svg xmlns='http://www.w3.org/2000/svg' width='{W}' height='{H}' viewBox='0 0 {W} {H}'><rect width='100%' height='100%' fill='#f7f7f5'/>" + ''.join(out) + '</svg>'
p = os.path.join(os.path.dirname(__file__), '..', 'wiring', 'esp32_pinout_v1.svg')
open(p, 'w', encoding='utf-8').write(svg)
print(p)
