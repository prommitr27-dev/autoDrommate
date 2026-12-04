# -*- coding: utf-8 -*-
"""ผังวงจร (schematic) autoDrommate v1 (2026-11-25) — แหล่งข้อมูลเดียวของ "ขาไหนต่อขาไหน"
สร้าง 3 อย่างจากไฟล์นี้ (รัน: python3 cad/wiring/schematic_v1.py)
  1) cad/wiring/autoDrommate_schematic_v1.scr  → เปิดใน Fusion Electronics (หน้า Schematic) พิมพ์ SCRIPT <ไฟล์> วาดเองทั้งหน้า
  2) engineering_project/wiring/schematic_v1.svg + .pdf  → ผังสี + ตารางต่อสายภาษาไทย (พิมพ์/เปิดในมือถือได้)
  3) ตรวจตัวเอง: ทุกสายต้องมีปลาย ≥ 2 จุด, ขา ESP32 ตรงกับ 19_PINMAP_AGV
อ้างอิง: 05 (ไฟ), 19 (ขา ESP32), 22 (คู่มือต่อสายตามเส้นทาง), wiring_v1.py (เส้นทางสาย 3D)
การต่อแบบ "ป้ายชื่อสาย": ขาที่มีป้ายชื่อเดียวกัน = ต่อถึงกัน (เช่น ป้าย PWM_L_A ที่ ESP32 GPIO16 กับที่ MDD3A IN M1A)
"""
import os, json, html, subprocess, collections

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))

# ---------- สาย (net): ชื่อ → (กลุ่ม, ความหมาย, สีสายที่แนะนำ, AWG) ----------
NETS = {
    'BAT+':        ('BAT',  'ขั้วบวกแบต ก่อนฟิวส์', 'แดง', 16),
    'BAT_FUSED':   ('BAT',  'หลังฟิวส์ 10 A ก่อนสวิตช์', 'แดง', 16),
    'BUS+':        ('BAT',  'ไฟ 11.1 V หลังสวิตช์ (ไฟเลี้ยง Pi/ESP32)', 'แดง', 16),
    'MOT+':        ('BAT',  'ไฟ 11.1 V หลัง E-stop (ไฟเลี้ยงมอเตอร์/เซอร์โว)', 'แดง-ขาว', 18),
    'GND':         ('GND',  'กราวด์รวม ทุกบอร์ดต้องถึงกัน', 'ดำ', 16),
    '6V_MOT':      ('MOT',  '6.0 V จาก XL4015 → MDD3A + แปรง', 'เหลือง', 20),
    '5V_PI':       ('5V',   '5.0 V จาก MINI560 (Pi) → Pi 5', 'แดง', 20),
    '5V_SERVO':    ('5V',   '5.0 V จาก MINI560 (เซอร์โว) → ขั้วสกรู V+ ของ PCA9685 → เซอร์โว (ผ่านแถวขาบนบอร์ด)', 'ส้ม', 20),
    '5V_ESP':      ('5V',   '5.0 V จาก Mini360 → ESP32 + พัดลม', 'ส้ม', 22),
    '3V3':         ('5V',   '3.3 V จากขา 3V3 ของ ESP32 → เซนเซอร์ทุกตัว', 'แดง', 26),
    'VBAT_SENSE':  ('SIG',  'แรงดันแบต /4 → ADC', 'ฟ้า', 26),
    'ESTOP_SENSE': ('SIG',  'MOT+ /4 → รู้ว่ากด E-stop', 'เทา', 26),
    'PWM_L_A':     ('SIG',  'PWM ล้อซ้าย A', 'น้ำตาล', 26),
    'PWM_L_B':     ('SIG',  'PWM ล้อซ้าย B', 'แดง', 26),
    'PWM_R_A':     ('SIG',  'PWM ล้อขวา A', 'ส้ม', 26),
    'PWM_R_B':     ('SIG',  'PWM ล้อขวา B', 'เหลือง', 26),
    'MOTL+':       ('MOT',  'มอเตอร์ล้อซ้าย +', 'แดง', 20),
    'MOTL-':       ('MOT',  'มอเตอร์ล้อซ้าย −', 'ดำ', 20),
    'MOTR+':       ('MOT',  'มอเตอร์ล้อขวา +', 'แดง', 20),
    'MOTR-':       ('MOT',  'มอเตอร์ล้อขวา −', 'ดำ', 20),
    'BRUSH_PWM':   ('SIG',  'สั่งมอเตอร์แปรง', 'เขียว', 26),
    'BRUSH+':      ('MOT',  'มอเตอร์แปรง +', 'เหลือง', 22),
    'BRUSH-':      ('MOT',  'มอเตอร์แปรง −', 'ดำ', 22),
    'SERVO_PAN':   ('SIG',  'PCA9685 ช่อง 0 → เซอร์โว Pan (เสียบปลั๊กเซอร์โวเดิมที่แถวขา 0)', 'ปลั๊กเซอร์โว', 0),
    'SERVO_TILT':  ('SIG',  'PCA9685 ช่อง 1 → เซอร์โว Tilt (เสียบปลั๊กเซอร์โวเดิมที่แถวขา 1)', 'ปลั๊กเซอร์โว', 0),
    'ENC_L_A':     ('SENS', 'encoder ซ้าย A', 'เหลือง', 26),
    'ENC_L_B':     ('SENS', 'encoder ซ้าย B', 'เขียว', 26),
    'ENC_R_A':     ('SENS', 'encoder ขวา A', 'เหลือง', 26),
    'ENC_R_B':     ('SENS', 'encoder ขวา B', 'เขียว', 26),
    'SDA':         ('SENS', 'I2C ข้อมูล (ToF x4 + IMU ต่อพ่วงกัน)', 'น้ำเงิน', 26),
    'SCL':         ('SENS', 'I2C นาฬิกา (ToF x4 + IMU ต่อพ่วงกัน)', 'เหลือง', 26),
    'XSHUT_FL':    ('SENS', 'ปิด/เปิด ToF หน้าซ้าย', 'ขาว', 26),
    'XSHUT_FR':    ('SENS', 'ปิด/เปิด ToF หน้าขวา', 'ขาว', 26),
    'XSHUT_SL':    ('SENS', 'ปิด/เปิด ToF ข้างซ้าย', 'ขาว', 26),
    'IR_L':        ('SENS', 'IR ซ้าย: ขา C เซนเซอร์ = AO โมดูล → ADC', 'เขียว', 26),
    'IR_R':        ('SENS', 'IR ขวา: ขา C เซนเซอร์ = AO โมดูล → ADC', 'เขียว', 26),
    'IRL_LED':     ('SENS', 'สาย LED IR ซ้าย: ขา A เซนเซอร์ ↔ แผ่น A บนบอร์ดโมดูล (R LED อยู่บนโมดูล)', 'ขาว', 26),
    'IRR_LED':     ('SENS', 'สาย LED IR ขวา: ขา A เซนเซอร์ ↔ แผ่น A บนบอร์ดโมดูล (R LED อยู่บนโมดูล)', 'ขาว', 26),
    'LED_G_DRV':   ('SIG',  'GPIO2 → R 150 Ω', 'เขียว', 26),
    'LED_R_DRV':   ('SIG',  'GPIO15 → R 150 Ω', 'แดง', 26),
    'LED_G':       ('SIG',  'R 150 Ω → LED ขาเขียว (บัดกรีที่ขา LED)', '—', 0),
    'LED_R':       ('SIG',  'R 150 Ω → LED ขาแดง (บัดกรีที่ขา LED)', '—', 0),
    'USB_ESP':     ('USB',  'สาย USB ESP32 ↔ Pi (ตัดเส้น 5 V)', 'สาย USB', 0),
    'USB_BRIO':    ('USB',  'สาย USB Brio ↔ Pi', 'สาย USB', 0),
}
GROUP_RGB = {'BAT': '#d81e1e', 'GND': '#222222', 'MOT': '#c9a200', '5V': '#ff7800', 'SIG': '#28a03c', 'SENS': '#1e6ee6', 'USB': '#787878'}
GROUP_TH = {'BAT': 'ไฟแบต 11.1 V', 'GND': 'กราวด์', 'MOT': 'ไฟ/สายมอเตอร์', '5V': 'ไฟ 5 V / 3.3 V', 'SIG': 'สัญญาณควบคุม', 'SENS': 'เซนเซอร์', 'USB': 'USB'}

# ---------- ชิ้นส่วน ----------
# (ref, ชื่อบนผัง (ASCII), ชื่อไทย, ที่อยู่ในหุ่น, ขาซ้าย [(ขา, net)], ขาขวา [(ขา, net)])
P = []
def part(ref, title, th, where, left, right, col, frame=None):
    P.append(dict(ref=ref, title=title, th=th, where=where, left=left, right=right, col=col, frame=frame))

# คอลัมน์ 0: แหล่งไฟ + ป้องกัน
part('BAT', 'BATTERY 3S 5200 (XT60)', 'แบต 3S 5200 mAh', 'ใต้ชั้นบน ท้ายหุ่น', [], [('+', 'BAT+'), ('-', 'GND')], 0)
part('F1', 'FUSE 10A (ATO)', 'ฟิวส์ 10 A', 'ชั้นบนหลัง', [('IN', 'BAT+')], [('OUT', 'BAT_FUSED')], 0)
part('SW1', 'MAIN SWITCH KCD4', 'สวิตช์หลัก', 'ฝาท้าย', [('1', 'BAT_FUSED')], [('2', 'BUS+')], 0)
part('ES1', 'E-STOP (NC)', 'ปุ่มหยุดฉุกเฉิน (ปกติปิด)', 'หลังคาฝาท้าย', [('NC1', 'BUS+')], [('NC2', 'MOT+')], 0)
# คอลัมน์ 1: power board
PB = 'POWER BOARD (perfboard 50x30)'
part('R1', 'R1 30k', 'ตัวต้านทาน 30 kΩ', 'power board', [('1', 'BUS+')], [('2', 'VBAT_SENSE')], 1, PB)
part('R2', 'R2 10k', 'ตัวต้านทาน 10 kΩ', 'power board', [('1', 'VBAT_SENSE')], [('2', 'GND')], 1, PB)
part('R3', 'R3 30k', 'ตัวต้านทาน 30 kΩ', 'power board', [('1', 'MOT+')], [('2', 'ESTOP_SENSE')], 1, PB)
part('R4', 'R4 10k', 'ตัวต้านทาน 10 kΩ', 'power board', [('1', 'ESTOP_SENSE')], [('2', 'GND')], 1, PB)
# คอลัมน์ 2: buck
part('U1', 'MINI560 5V (Pi)', 'บัค MINI560 Pi (5.0 V คงที่)', 'โซน buck หน้าซ้าย', [('IN+', 'BUS+'), ('IN-', 'GND')], [('OUT+', '5V_PI'), ('OUT-', 'GND')], 2)
part('U4', 'Mini360 set 5.0V (ESP32)', 'บัค Mini360 (ตั้ง 5.0 V)', 'โซน buck หน้าซ้าย', [('IN+', 'BUS+'), ('IN-', 'GND')], [('OUT+', '5V_ESP'), ('OUT-', 'GND')], 2)
part('U3', 'XL4015 set 6.0V (motors)', 'บัค XL4015 มีจอ (ตั้ง 6.0 V)', 'ชั้นบนหน้าซ้าย', [('IN+', 'MOT+'), ('IN-', 'GND')], [('OUT+', '6V_MOT'), ('OUT-', 'GND')], 2)
part('U2', 'MINI560 5V (servo)', 'บัค MINI560 เซอร์โว (5.0 V คงที่)', 'ชั้นบนหลัง', [('IN+', 'MOT+'), ('IN-', 'GND')], [('OUT+', '5V_SERVO'), ('OUT-', 'GND')], 2)
part('C1', 'C1 1000uF 16V', 'ตัวเก็บประจุ 1000 µF (คร่อมขั้ว V+/GND ของ PCA9685)', 'ขั้วสกรู PCA9685', [('+', '5V_SERVO')], [('-', 'GND')], 2)
part('C2', 'C2 470uF 16V', 'ตัวเก็บประจุ 470 µF (ที่ขา 5V ของ ESP32)', 'บอร์ดขยาย ESP32', [('+', '5V_ESP')], [('-', 'GND')], 2)
part('FAN', 'FAN 40mm 5V', 'พัดลม 40 mm (หมุนตลอด)', 'ฝาท้าย', [('+', '5V_ESP'), ('-', 'GND')], [], 2)
# คอลัมน์ 3: ESP32
part('ESP', 'ESP32 DevKit (WROOM-32)', 'ESP32 DevKit บนบอร์ดขยาย', 'ชั้นบนหน้าขวา',
     [('5V/VIN', '5V_ESP'), ('GND', 'GND'), ('3V3', '3V3'), ('GPIO36', 'VBAT_SENSE'), ('GPIO39', 'ESTOP_SENSE'),
      ('GPIO2', 'LED_G_DRV'), ('GPIO15', 'LED_R_DRV'), ('USB', 'USB_ESP')],
     [('GPIO16', 'PWM_L_A'), ('GPIO17', 'PWM_L_B'), ('GPIO18', 'PWM_R_A'), ('GPIO19', 'PWM_R_B'), ('GPIO4', 'BRUSH_PWM'),
      ('GPIO34', 'ENC_L_A'), ('GPIO35', 'ENC_L_B'), ('GPIO25', 'ENC_R_A'), ('GPIO26', 'ENC_R_B'),
      ('GPIO21', 'SDA'), ('GPIO22', 'SCL'), ('GPIO23', 'XSHUT_FL'), ('GPIO14', 'XSHUT_FR'), ('GPIO5', 'XSHUT_SL'),
      ('GPIO32', 'IR_L'), ('GPIO33', 'IR_R')], 3)
# คอลัมน์ 4: ขับเคลื่อน
part('MDD', 'Cytron MDD3A', 'ไดรเวอร์มอเตอร์ MDD3A', 'ใต้ชั้นบน กลาง',
     [('VB+', '6V_MOT'), ('VB-', 'GND'), ('IN M1A', 'PWM_L_A'), ('IN M1B', 'PWM_L_B'), ('IN M2A', 'PWM_R_A'), ('IN M2B', 'PWM_R_B'), ('GND', 'GND')],
     [('OUT M1A', 'MOTL+'), ('OUT M1B', 'MOTL-'), ('OUT M2A', 'MOTR+'), ('OUT M2B', 'MOTR-')], 4)
part('ML', 'LEFT WHEEL GA370 + encoder', 'มอเตอร์ล้อซ้าย + encoder', 'ซุ้มล้อซ้าย',
     [('M+', 'MOTL+'), ('M-', 'MOTL-')], [('VCC', '3V3'), ('GND', 'GND'), ('A', 'ENC_L_A'), ('B', 'ENC_L_B')], 4)
part('MR', 'RIGHT WHEEL GA370 + encoder', 'มอเตอร์ล้อขวา + encoder', 'ซุ้มล้อขวา',
     [('M+', 'MOTR+'), ('M-', 'MOTR-')], [('VCC', '3V3'), ('GND', 'GND'), ('A', 'ENC_R_A'), ('B', 'ENC_R_B')], 4)
part('Q2', 'BRUSH MOSFET module', 'โมดูล MOSFET มอเตอร์แปรง', 'ชั้นบนหน้า',
     [('VIN+', '6V_MOT'), ('VIN-', 'GND'), ('SIG', 'BRUSH_PWM'), ('GND', 'GND')], [('OUT+', 'BRUSH+'), ('OUT-', 'BRUSH-')], 4)
part('MB', 'BRUSH MOTOR N20', 'มอเตอร์แปรง N20', 'ชุดแปรงหน้า', [('+', 'BRUSH+'), ('-', 'BRUSH-')], [], 4)
part('D1', 'D1 1N4007 (band to +)', 'ไดโอด 1N4007 คร่อมมอเตอร์แปรง', 'ที่ขั้วมอเตอร์แปรง', [('K band', 'BRUSH+')], [('A', 'BRUSH-')], 4)
# คอลัมน์ 5: เซนเซอร์
TOF = lambda xs: [('VIN', '3V3'), ('GND', 'GND'), ('SDA', 'SDA'), ('SCL', 'SCL')] + ([('XSHUT', xs)] if xs else [])
part('TOF1', 'ToF FRONT-LEFT VL53L0X', 'ToF หน้าซ้าย', 'กระโปรงหน้าซ้าย', TOF('XSHUT_FL'), [], 5)
part('TOF2', 'ToF FRONT-RIGHT VL53L0X', 'ToF หน้าขวา', 'กระโปรงหน้าขวา', TOF('XSHUT_FR'), [], 5)
part('TOF3', 'ToF SIDE-LEFT VL53L1X', 'ToF ข้างซ้าย (ต่ำ)', 'ข้างซ้าย หลังล้อ', TOF('XSHUT_SL'), [], 5)
part('TOF4', 'ToF SIDE-RIGHT VL53L1X (no XSHUT)', 'ToF ข้างขวา (ต่ำ) ไม่ต่อ XSHUT', 'ข้างขวา หลังล้อ', TOF(None), [], 5)
part('IMU', 'IMU BNO055 (ADR to GND = 0x28)', 'IMU BNO055', 'พื้นกลาง (แผ่นเทปโฟม)', [('VIN', '3V3'), ('GND', 'GND'), ('SDA', 'SDA'), ('SCL', 'SCL'), ('ADR', 'GND')], [], 5)
part('IR1', 'IR LEFT TCRT5000', 'IR ซ้าย TCRT5000 (ถอดจากโมดูล ต่อสาย 4 เส้น)', 'มุมหน้าซ้าย ช่องในพื้น', [('A (LED)', 'IRL_LED'), ('K', 'GND'), ('C', 'IR_L'), ('E', 'GND')], [], 6)
part('M9', 'IR MODULE L (LM393 4-pin)', 'บอร์ดโมดูล TCRT5000 ซ้าย (R LED + R ดึงขึ้น + LM393 บนบอร์ด, DO ไม่ใช้)', 'บนพื้น A ใกล้มุมซ้าย (ที่ยึดรอ job 227)', [('VCC', '3V3'), ('GND', 'GND')], [('AO', 'IR_L'), ('A pad', 'IRL_LED')], 6)
part('IR2', 'IR RIGHT TCRT5000', 'IR ขวา TCRT5000 (ถอดจากโมดูล ต่อสาย 4 เส้น)', 'มุมหน้าขวา ช่องในพื้น', [('A (LED)', 'IRR_LED'), ('K', 'GND'), ('C', 'IR_R'), ('E', 'GND')], [], 6)
part('M10', 'IR MODULE R (LM393 4-pin)', 'บอร์ดโมดูล TCRT5000 ขวา (R LED + R ดึงขึ้น + LM393 บนบอร์ด, DO ไม่ใช้)', 'บนพื้น A ใกล้มุมขวา (ที่ยึดรอ job 227)', [('VCC', '3V3'), ('GND', 'GND')], [('AO', 'IR_R'), ('A pad', 'IRR_LED')], 6)
# คอลัมน์ 6: Pi + กล้อง + เซอร์โว + ไฟสถานะ
part('PI', 'RASPBERRY PI 5', 'Raspberry Pi 5', 'ชั้นบนหลังซ้าย',
     [('USB-C VBUS', '5V_PI'), ('USB-C GND', 'GND'), ('USB-A #1', 'USB_ESP'), ('USB-A #2', 'USB_BRIO'), ('pin9 GND', 'GND')], [], 7)
part('CAM', 'LOGITECH BRIO (USB)', 'กล้อง Brio', 'บน Pan-Tilt', [('USB', 'USB_BRIO')], [], 7)
part('PCA', 'PCA9685 16ch servo driver (I2C 0x40)', 'บอร์ดเซอร์โว PCA9685 (มีแล้ว)', 'ชั้นบนหน้า ใต้รูสาย Pan-Tilt',
     [('VCC', '3V3'), ('GND', 'GND'), ('SDA', 'SDA'), ('SCL', 'SCL'), ('OE', 'GND'), ('V+ terminal', '5V_SERVO'), ('GND terminal', 'GND')],
     [('CH0 PWM', 'SERVO_PAN'), ('CH1 PWM', 'SERVO_TILT')], 7)
part('SV1', 'SERVO PAN MG996R', 'เซอร์โว Pan', 'Pan-Tilt', [('S orange', 'SERVO_PAN'), ('V+ red', '5V_SERVO'), ('GND brown', 'GND')], [], 7)
part('SV2', 'SERVO TILT MG996R', 'เซอร์โว Tilt', 'Pan-Tilt', [('S orange', 'SERVO_TILT'), ('V+ red', '5V_SERVO'), ('GND brown', 'GND')], [], 7)
part('R7', 'R7 150', 'ตัวต้านทาน 150 Ω (เขียว)', 'ที่ขา LED', [('1', 'LED_G_DRV')], [('2', 'LED_G')], 7)
part('R8', 'R8 150', 'ตัวต้านทาน 150 Ω (แดง)', 'ที่ขา LED', [('1', 'LED_R_DRV')], [('2', 'LED_R')], 7)
part('LED1', 'STATUS LED red/green (common K)', 'ไฟสถานะ 2 สี ขาร่วมแคโทด', 'หลังคาฝาท้าย ข้าง E-stop', [('G', 'LED_G'), ('R', 'LED_R'), ('K', 'GND')], [], 7)

NOTES = [
    'Follow each wire down to its named bus at the bottom. Dot = joined, plain crossing = not joined. All GND labels are one net. Disconnect battery before wiring.',
    'Set XL4015 = 6.0V and Mini360 = 5.0V with a meter BEFORE connecting loads; check both MINI560 = 5.0V (fixed).',
    'ESP32 GPIO pins are 3.3V only. All GND must be common (power board).',
    'USB ESP32-Pi: data only (cut the 5V wire). Pi config.txt: usb_max_current_enable=1',
    'E-stop (NC) cuts MOT+ : wheels, brush, servos stop; Pi + ESP32 stay on. No software power cut (stop = PWM 0).',
    'Servos plug into PCA9685 CH0 (pan) / CH1 (tilt). ESP32 GPIO12, GPIO13 and GPIO27 are spare.',
]

# ---------- ตรวจตัวเอง ----------
def check():
    ends = collections.defaultdict(list)
    for p in P:
        for pin, n in p['left'] + p['right']:
            if n not in NETS:
                raise SystemExit('ไม่รู้จัก net %s ที่ %s.%s' % (n, p['ref'], pin))
            ends[n].append((p['ref'], pin))
    for n in NETS:
        if len(ends[n]) < 2:
            raise SystemExit('net %s มีปลายเดียว: %s' % (n, ends[n]))
    esp = {pin: n for pin, n in [x for p in P if p['ref'] == 'ESP' for x in p['left'] + p['right']]}
    gp = sorted(int(k[4:]) for k in esp if k.startswith('GPIO'))
    assert gp == sorted([16, 17, 18, 19, 34, 35, 25, 26, 4, 21, 22, 23, 14, 5, 32, 33, 36, 39, 2, 15]), gp
    return ends

# ---------- วางตำแหน่ง (หน่วย mm, y ขึ้นบน แบบ EAGLE; ทุกค่าเป็นทวีคูณของ 2.54) ----------
G = 2.54
PITCH = 2 * G          # ระยะขา
STUB = 3 * G           # สายสั้นจากขอบกล่องถึงป้าย
CH = 1.27 * 0.95       # ความกว้างตัวอักษรโดยประมาณที่ขนาด 1.27
def snap(v):
    return round(v / G) * G

LABEL_ONLY = {'GND'}     # กราวด์ใช้ป้ายชื่อ (เหมือนสัญลักษณ์กราวด์) นอกนั้นลากเส้นจริง
TP = G                   # ระยะระหว่างเส้นแนวตั้งในช่องเดินสาย
MARG = 5 * G             # ระยะจากขอบกล่องถึงเส้นแรก (มีที่ให้ป้าย GND)
EXT = 0.635              # ต่อปลายเส้นแนวตั้งเลยแถวขา กันปลายไปแตะเส้นอื่น


def pins_xy(p):
    out = []
    for i, (pin, n) in enumerate(p['left']):
        out.append(('L', pin, n, p['x'], p['y'] - PITCH * (i + 1)))
    for i, (pin, n) in enumerate(p['right']):
        out.append(('R', pin, n, p['x'] + p['w'], p['y'] - PITCH * (i + 1)))
    return out


def layout():
    """วางกล่องเป็นคอลัมน์ ระหว่างคอลัมน์เป็น "ช่องเดินสาย" (channel) ที่มีเส้นแนวตั้งของแต่ละสาย
    ช่อง c อยู่ซ้ายคอลัมน์ c (ขาซ้ายของคอลัมน์ c และขาขวาของคอลัมน์ c-1 ใช้ช่องนี้)
    คอลัมน์คู่/คี่ เลื่อนแถวขาห่างกันครึ่งระยะขา → ขาจาก 2 ฝั่งของช่องไม่อยู่แถวเดียวกัน (เส้นไม่ทับกัน)"""
    cols = collections.defaultdict(list)
    for p in P:
        cols[p['col']].append(p)
        ln = max([len(a) for a, _ in p['left']] or [0])
        rn = max([len(a) for a, _ in p['right']] or [0])
        p['w'] = snap(max((ln + rn) * CH + 4 * G, len(p['title']) * CH * 1.2 * 0.75 + 2 * G, 6 * G) + G)
        p['h'] = (max(len(p['left']), len(p['right']), 1) + 1) * PITCH
    ncol = max(cols) + 1
    # ช่องที่แต่ละสายใช้
    use = collections.defaultdict(list)            # ช่อง -> [net ...] (ตามลำดับที่พบ)
    for c in range(ncol):
        for p in cols[c]:
            for side, pin, n in [('L', a, b) for a, b in p['left']] + [('R', a, b) for a, b in p['right']]:
                if n in LABEL_ONLY:
                    continue
                ch = c if side == 'L' else c + 1
                if n not in use[ch]:
                    use[ch].append(n)
    x = 0.0
    chx = {}
    for c in range(ncol + 1):
        chx[c] = x + MARG
        x += 2 * MARG + max(len(use[c]) - 1, 0) * TP
        x = snap(x + G)
        if c == ncol:
            break
        y = 0.0
        for p in cols[c]:
            p['x'] = x
            p['y'] = round(y / PITCH) * PITCH - (0 if c % 2 == 0 else G)
            y -= p['h'] + 2 * PITCH
        x += max(p['w'] for p in cols[c])
    width = x
    # ตำแหน่งเส้นแนวตั้ง
    track = {}
    for c, nets in use.items():
        for i, n in enumerate(nets):
            track[(c, n)] = chx[c] + i * TP
    # แถวขาของแต่ละสายในแต่ละช่อง
    rows = collections.defaultdict(list)            # (ช่อง, net) -> [(pin x, pin y)]
    for p in P:
        for side, pin, n, px, py in pins_xy(p):
            if n in LABEL_ONLY:
                continue
            ch = p['col'] if side == 'L' else p['col'] + 1
            rows[(ch, n)].append((px, py))
    multi = [n for n in NETS if n not in LABEL_ONLY and len({c for (c, nn) in rows if nn == n}) > 1]
    ybox = min(p['y'] - p['h'] for p in P)
    busy = {n: ybox - 4 * G - i * G for i, n in enumerate(multi)}
    segs, dots, labels = [], [], []                  # segs: (net, x1, y1, x2, y2, kind)
    for (ch, n), pts in rows.items():
        tx = track[(ch, n)]
        ys = [py for _, py in pts]
        top = max(ys) + EXT
        bot = busy[n] if n in busy else min(ys) - EXT
        segs.append((n, tx, top, tx, bot, 'v'))
        for px, py in pts:
            segs.append((n, px, py, tx, py, 'h'))
            dots.append((n, tx, py))
        if n in busy:
            dots.append((n, tx, busy[n]))
    for n, yb in busy.items():
        xs = [track[(c, nn)] for (c, nn) in rows if nn == n]
        segs.append((n, min(xs), yb, max(xs), yb, 'b'))
        labels.append((n, min(xs) + 1.0, yb))
    globals().update(SEGS=segs, DOTS=dots, BUSLAB=labels, YBUS=(min(busy.values()) if busy else ybox))
    return width


# ---------- ไฟล์ .scr สำหรับ Fusion Electronics ----------
def f(v):
    return '%.2f' % v

def write_scr(path):
    L = ['# autoDrommate schematic v1 (generated by cad/wiring/schematic_v1.py, 2026-11-25) - do not edit by hand',
         '# Open a NEW Electronics Design > Schematic, then in the command line type:  SCRIPT <path to this file>',
         'SET UNDO_LOG OFF;', 'GRID MM 0.01 OFF;', 'SET WIRE_BEND 2;', 'CHANGE FONT VECTOR;', 'CHANGE STYLE CONTINUOUS;']
    frames = collections.defaultdict(list)
    for p in P:
        x0, y0, x1, y1 = p['x'], p['y'], p['x'] + p['w'], p['y'] - p['h']
        L.append('LAYER 94;')
        L.append('CHANGE WIDTH 0.254;' if p['w'] else '')
        L.append('WIRE 0.254 (%s %s) (%s %s) (%s %s) (%s %s) (%s %s);' % (f(x0), f(y0), f(x1), f(y0), f(x1), f(y1), f(x0), f(y1), f(x0), f(y0)))
        L.append('LAYER 95;')
        L.append('CHANGE SIZE 1.778;')
        L.append("TEXT '%s: %s' R0 (%s %s);" % (p['ref'], p['title'], f(x0), f(y0 + 0.8)))
        L.append('LAYER 97;')
        L.append('CHANGE SIZE 1.27;')
        for side, pin, n, x, y in pins_xy(p):
            if side == 'L':
                L.append("TEXT '%s' R0 (%s %s);" % (pin, f(x + 0.8), f(y - 0.6)))
            else:
                L.append("TEXT '%s' R0 (%s %s);" % (pin, f(x - 0.8 - len(pin) * CH), f(y - 0.6)))
        if p['frame']:
            frames[p['frame']].append(p)
    for name, ps in frames.items():
        x0 = min(p['x'] for p in ps) - 4 * G
        x1 = max(p['x'] + p['w'] for p in ps) + 4 * G
        y0 = max(p['y'] for p in ps) + 3 * G
        y1 = min(p['y'] - p['h'] for p in ps) - 2 * G
        L += ['LAYER 97;', 'CHANGE STYLE SHORTDASH;',
              'WIRE 0.254 (%s %s) (%s %s) (%s %s) (%s %s) (%s %s);' % (f(x0), f(y0), f(x1), f(y0), f(x1), f(y1), f(x0), f(y1), f(x0), f(y0)),
              'CHANGE STYLE CONTINUOUS;', 'CHANGE SIZE 1.778;', "TEXT '%s' R0 (%s %s);" % (name, f(x0), f(y0 + 0.8))]
    L.append('CHANGE SIZE 1.27;')
    for p in P:                                   # GND: สายสั้น + ป้าย
        for side, pin, n, x, y in pins_xy(p):
            if n not in LABEL_ONLY:
                continue
            xe = x - STUB if side == 'L' else x + STUB
            L.append("NET '%s' (%s %s) (%s %s);" % (n, f(x), f(y), f(xe), f(y)))
            L.append('LABEL %s (%s %s) (%s %s);' % ('R180' if side == 'L' else 'R0', f((x + xe) / 2), f(y), f(xe), f(y)))
    for kind in ('v', 'b', 'h'):                  # เส้นแนวตั้งก่อน แล้วรางล่าง แล้วเส้นจากขา (ปลายไปจบบนเส้นของสายตัวเอง = ต่อกัน)
        for n, x1, y1, x2, y2, k in SEGS:
            if k == kind:
                L.append("NET '%s' (%s %s) (%s %s);" % (n, f(x1), f(y1), f(x2), f(y2)))
    for n, x, y in BUSLAB:
        L.append('LABEL R0 (%s %s) (%s %s);' % (f(x), f(y), f(x), f(y + 0.3)))
    ytxt = YBUS - 6 * G
    L += ['LAYER 97;', 'CHANGE SIZE 2.54;', "TEXT 'NOTES' R0 (0 %s);" % f(ytxt), 'CHANGE SIZE 1.778;']
    for i, t in enumerate(NOTES):
        L.append("TEXT '%d. %s' R0 (0 %s);" % (i + 1, t, f(ytxt - (i + 1) * 2 * G)))
    L += ['GRID MM 2.54 ON;', 'SET UNDO_LOG ON;', 'WINDOW FIT;']
    L = [l for l in L if l]
    open(path, 'w', encoding='ascii', newline='\r\n').write('\n'.join(L) + '\n')

# ---------- SVG สี (ใช้ในเอกสาร/PDF) ----------
def write_svg(path, width):
    S = 4.0   # px ต่อ mm
    ymin = YBUS - 6 * G
    ymax = max(p['y'] for p in P) + 12 * G
    W, H = width * S + 40, (ymax - ymin) * S + 40
    X = lambda x: 20 + x * S
    Y = lambda y: 20 + (ymax - y) * S
    o = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-family="Loma, Noto Sans Thai, Leelawadee UI, sans-serif">' % (W, H, W, H),
         '<rect width="100%" height="100%" fill="#ffffff"/>']
    frames = collections.defaultdict(list)
    for p in P:
        if p['frame']:
            frames[p['frame']].append(p)
    for name, ps in frames.items():
        x0 = min(p['x'] for p in ps) - 4 * G
        x1 = max(p['x'] + p['w'] for p in ps) + 4 * G
        y0 = max(p['y'] for p in ps) + 3 * G
        y1 = min(p['y'] - p['h'] for p in ps) - 2 * G
        o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#f4f4f8" stroke="#667" stroke-dasharray="8 5" stroke-width="1.5"/>' % (X(x0), Y(y0), (x1 - x0) * S, (y0 - y1) * S))
        o.append('<text x="%.1f" y="%.1f" font-size="15" font-weight="bold" fill="#445">%s</text>' % (X(x0) + 4, Y(y0) - 6, html.escape(name)))
    for p in P:
        x0, y0 = X(p['x']), Y(p['y'])
        o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="4" fill="#fffdf2" stroke="#333" stroke-width="2"/>' % (x0, y0, p['w'] * S, p['h'] * S))
        o.append('<text x="%.1f" y="%.1f" font-size="14" font-weight="bold" fill="#111">%s</text>' % (x0, y0 - 18, html.escape(p['ref'] + ': ' + p['title'])))
        o.append('<text x="%.1f" y="%.1f" font-size="12" fill="#555">%s · %s</text>' % (x0, y0 - 4, html.escape(p['th']), html.escape(p['where'])))
        for side, pin, n, x, y in pins_xy(p):
            c = GROUP_RGB[NETS[n][0]]
            o.append('<circle cx="%.1f" cy="%.1f" r="3" fill="%s"/>' % (X(x), Y(y), c))
            if side == 'L':
                o.append('<text x="%.1f" y="%.1f" font-size="12" fill="#222">%s</text>' % (X(x) + 4, Y(y) + 4, html.escape(pin)))
            else:
                o.append('<text x="%.1f" y="%.1f" font-size="12" fill="#222" text-anchor="end">%s</text>' % (X(x) - 4, Y(y) + 4, html.escape(pin)))
            if n in LABEL_ONLY:
                xe = x - STUB if side == 'L' else x + STUB
                o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="2.5"/>' % (X(x), Y(y), X(xe), Y(y), c))
                o.append('<text x="%.1f" y="%.1f" font-size="12" font-weight="bold" fill="%s" text-anchor="%s">%s</text>' % (X(xe) + (-3 if side == 'L' else 3), Y(y) + 4, c, 'end' if side == 'L' else 'start', html.escape(n)))
    for n, x1, y1, x2, y2, k in SEGS:
        o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="2"/>' % (X(x1), Y(y1), X(x2), Y(y2), GROUP_RGB[NETS[n][0]]))
    for n, x, y in DOTS:
        o.append('<circle cx="%.1f" cy="%.1f" r="2.6" fill="%s"/>' % (X(x), Y(y), GROUP_RGB[NETS[n][0]]))
    for n, x, y in BUSLAB:
        o.append('<text x="%.1f" y="%.1f" font-size="11" font-weight="bold" fill="%s">%s</text>' % (X(x), Y(y) - 2, GROUP_RGB[NETS[n][0]], html.escape(n)))
    # คำอธิบายสี
    lx, ly = X(0), Y(ymin + 4 * G)
    for i, (g, c) in enumerate(GROUP_RGB.items()):
        o.append('<rect x="%.1f" y="%.1f" width="18" height="10" fill="%s"/>' % (lx + i * 150, ly - 9, c))
        o.append('<text x="%.1f" y="%.1f" font-size="13" fill="#222">%s</text>' % (lx + i * 150 + 24, ly, html.escape(GROUP_TH[g])))
    o.append('</svg>')
    open(path, 'w', encoding='utf-8').write('\n'.join(o))
    return W, H

# ---------- PDF: หน้า 1 ผัง + หน้าถัดไปตารางทีละสาย ----------
def write_pdf(svg_path, pdf_path, ends, W, H):
    rows = []
    th_of = {p['ref']: p for p in P}
    order = ['BAT', 'GND', '5V', 'MOT', 'SIG', 'SENS', 'USB']
    for g in order:
        rows.append('<tr class="grp"><td colspan="4" style="background:%s">%s</td></tr>' % (GROUP_RGB[g], html.escape(GROUP_TH[g])))
        for n, (gg, mean, col, awg) in NETS.items():
            if gg != g:
                continue
            pts = '<br>'.join('☐ <b>%s</b> %s <span class="pin">ขา %s</span> <span class="where">(%s)</span>' % (
                html.escape(r), html.escape(th_of[r]['th']), html.escape(pin), html.escape(th_of[r]['where'])) for r, pin in ends[n])
            rows.append('<tr><td class="net" style="color:%s">%s</td><td>%s</td><td>%s%s</td><td><div class="pts" style="column-count:%d">%s</div></td></tr>' % (
                GROUP_RGB[g], html.escape(n), html.escape(mean), html.escape(col), (' %d AWG' % awg) if awg else '', 1 if len(ends[n]) < 7 else 3, pts))
    svg = open(svg_path, encoding='utf-8').read()
    doc = '''<!doctype html><html><head><meta charset="utf-8"><style>
@page { size: A3 landscape; margin: 8mm; }
body { font-family: Loma, "Noto Sans Thai", "Leelawadee UI", sans-serif; color:#111; }
.sheet { page-break-after: always; } .sheet svg { width: 100%%; height: auto; }
h1 { font-size: 20px; margin: 0 0 4px 0; } p { margin: 2px 0 6px 0; font-size: 13px; }
table { border-collapse: collapse; width: 100%%; font-size: 12.5px; } td, th { border: 1px solid #aaa; padding: 3px 6px; vertical-align: top; }
tr.grp td { color: #fff; font-weight: bold; font-size: 14px; } td.net { font-weight: bold; white-space: nowrap; }
.pin { color:#0a4; font-weight:bold; } .where { color:#777; font-size: 11px; } tr { page-break-inside: auto; } td:nth-child(2) { width: 22%%; } td:nth-child(3) { width: 9%%; white-space: nowrap; }
</style></head><body>
<div class="sheet"><h1>autoDrommate ผังวงจร v1 (2026-11-25)</h1>
<p>อ่านแบบนี้: <b>เดินตามเส้นจากขา</b> ลงไปที่รางด้านล่าง (ชื่อสายเขียนไว้บนราง) แล้วตามรางไปขาปลายทาง · จุดกลม = จุดต่อ เส้นไขว้กันโดยไม่มีจุด = ไม่ต่อ · <b>GND ใช้ป้ายชื่อ</b> ทุกป้าย GND ต่อถึงกันหมด · ถอดแบตก่อนต่อทุกครั้ง · ตั้ง XL4015 = 6.0 V, Mini360 = 5.0 V ด้วยมิเตอร์ และวัดว่า MINI560 ทั้ง 2 ตัวได้ 5.0 V ก่อนต่อโหลด · เส้นทางเดินสายในตัวหุ่นดู 22_WIRING_GUIDE</p>
%s</div>
<h1>ตารางต่อสาย: สายแต่ละเส้นต้องไปถึงขาไหนบ้าง (ติ๊ก ☐ เมื่อต่อแล้ว)</h1>
<p>สายที่มีหลายปลาย (เช่น GND, 3V3, SDA, SCL) ให้ต่อพ่วงหรือแยกกิ่งจากจุดเดียวกัน · ช่องสีสายเป็นสีที่แนะนำ ใช้สีอื่นได้แต่ต้องจดไว้ · "—" = บัดกรีตรงที่ตัวอุปกรณ์ ไม่ต้องเดินสายยาว</p>
<table><tr><th>ป้าย (net)</th><th>คืออะไร</th><th>สี / ขนาดสาย</th><th>ปลายสายทุกจุด</th></tr>
%s</table></body></html>''' % (svg, '\n'.join(rows))
    hp = pdf_path[:-4] + '.html'
    open(hp, 'w', encoding='utf-8').write(doc)
    js = "const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();await p.goto('file://%s');await p.pdf({path:'%s',format:'A3',landscape:true,printBackground:true});await b.close();})();" % (hp, pdf_path)
    edge = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
    if os.name == 'nt' and os.path.exists(edge):   # Windows ไม่มี playwright → ใช้ Edge headless
        import pathlib
        subprocess.run([edge, '--headless', '--disable-gpu', '--no-pdf-header-footer', '--print-to-pdf=' + os.path.abspath(pdf_path), pathlib.Path(hp).resolve().as_uri()], check=True, timeout=90)
    else:
        subprocess.run(['node', '-e', js], check=True)
    os.remove(hp)


if __name__ == '__main__':
    ends = check()
    width = layout()
    write_scr(os.path.join(HERE, 'autoDrommate_schematic_v1.scr'))
    out = os.path.join(REPO, 'engineering_project', 'wiring')
    os.makedirs(out, exist_ok=True)
    svg = os.path.join(out, 'schematic_v1.svg')
    W, H = write_svg(svg, width)
    write_pdf(svg, os.path.join(out, 'schematic_v1.pdf'), ends, W, H)
    json.dump({n: ends[n] for n in NETS}, open(os.path.join(out, 'schematic_v1_netlist.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('ชิ้น %d, สาย %d, ปลายสาย %d' % (len(P), len(NETS), sum(len(v) for v in ends.values())))
