"""layout v4 ชั้นบน (2026-11-14): ขนาดบอร์ดจริงจาก datasheet/โมเดล + ข้อจำกัดจาก Fusion (บากหลบล้อ, รอยต่อ, หัวน็อต)"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from svgkit import SVG
S = 3
OX, OY = 40, 110
R = []  # (name, x0, y0, x1, y1)
def rect(x0, y0, x1, y1, fill, lines=(), fs=11, dash=False, stroke="#333", tc="#000"):
    s.box(OX + x0*S, OY + y0*S, (x1-x0)*S, (y1-y0)*S, list(lines), fill, fs, tc, dash, stroke, rx=2)
s = SVG(1340, 1000)
s.text(40, 34, "autoDrommate — ผังชั้นบน v4 (เสนอ) มุมมองจากบน หน้าอยู่ด้านบน หน่วย mm", 20, bold=True)
s.text(40, 60, "เปลี่ยนจาก v3: Pi ย้ายพ้นยาง · buck ทั้งหมดไปแถวซ้ายในทางลม · ESP32 ไปขวา (ช่วย CG ที่เยื้องซ้าย) · ขนาดบอร์ดจริงทุกชิ้น", 13, "#c0392b")
s.text(40, 82, "แดงทึบ = ห้ามวาง (บากหลบล้อ ยางสูงถึง z 58 > ชิ้นบนชั้น z 49+) · ส้มประ = แนวรอยต่อชั้นบน (ชิ้นหน้า ≤ 120 / ชิ้นหลัง ≥ 120)", 13, "#555")
rect(25, 10, 225, 245, "#f4f6fa", stroke="#1f3b73")
rect(25, 73, 37, 147, "#e74c3c"); rect(213, 73, 225, 147, "#e74c3c")
s.add(f'<line x1="{OX+25*S}" y1="{OY+120*S}" x2="{OX+225*S}" y2="{OY+120*S}" stroke="#e67e22" stroke-width="2" stroke-dasharray="8,5"/>')
s.add(f'<line x1="{OX+25*S}" y1="{OY+140*S}" x2="{OX+225*S}" y2="{OY+140*S}" stroke="#e67e22" stroke-width="1" stroke-dasharray="3,4"/>')
for (x, y) in [(50,124),(95,124),(155,124),(200,124),(50,136),(95,136),(155,136),(200,136)]:
    s.add(f'<circle cx="{OX+x*S}" cy="{OY+y*S}" r="{3*S}" fill="#f5cba7" stroke="#e67e22"/>')
for (x, y) in [(32,60),(218,60),(45,150),(205,150),(45,235),(205,235)]:
    s.add(f'<circle cx="{OX+x*S}" cy="{OY+y*S}" r="{3*S}" fill="#d5d8dc" stroke="#333"/>')
# อุปกรณ์
rect(40, 12, 87.6, 37.2, "#f9d77e", ["XL4005 6V", "43.2x20.8 ในราง"], 10)
rect(40, 40, 77.4, 62.4, "#f9d77e", ["MINI560 Pi", "33x18 ในราง"], 10)
rect(40, 64.6, 77.4, 87, "#f9d77e", ["MINI560 servo"], 10)
rect(40, 89.2, 61.6, 104.7, "#f9d77e", ["Mini360"], 9)
rect(158, 12, 211.4, 80.2, "#9fc5e8", ["ESP32 + บอร์ดขยาย", "53.4 x 68.2", "(โมเดลของ Joo)"], 11)
rect(95, 72, 155, 112, "#666", ["Pan-Tilt"], 11, tc="white")
rect(25, 150, 110, 206, "#9fd59f", ["Pi 5 (85x56)", "เจาะแล้ว"], 12)
rect(112, 192, 138, 218, "none", ["LiDAR"], 10, dash=True, stroke="#8e44ad", tc="#8e44ad")
rect(180, 190, 220, 230, "#fadbd8", ["ปุ่มฉุกเฉิน"], 10, tc="#922b21")
rect(158, 85, 210, 185, "none", ["ว่าง:", "ขั้วต่อ/สาย", "ToF, IMU"], 11, dash=True, stroke="#999", tc="#777")
s.line([(OX+60*S, OY+240*S), (OX+60*S, OY+212*S)], "#1f618d", 4)
s.line([(OX+70*S, OY+148*S), (OX+91*S, OY+115*S), (OX+91*S, OY+8*S)], "#1f618d", 4)
s.text(OX+62*S, OY+252*S, "พัดลม 40 mm ที่ผนังท้ายซ้าย (ลมเข้า)", 12, "#1f618d", "middle")
s.text(OX+91*S, OY+2*S, "ลมออกหน้าซ้าย", 12, "#1f618d", "middle")
s.text(OX+125*S, OY+268*S, "ทางลม: พัดลม → Pi → buck ทั้ง 4 → ออกหน้า", 13, "#1f618d", "middle")
x = 760
notes = [
 ("ขนาดที่ใช้ (ที่มา)", True),
 ("• MDD3A 48.26x41.66 รู Ø3 ห่าง 43.18x36.58 [datasheet Cytron]", False),
 ("   อยู่ชั้นล่าง ค่าเดิม 84.5x62 ผิด", False),
 ("• MINI560 29x18 (รูปวาด 33x18) ไม่มีรูยึด [datasheet DE077]", False),
 ("   → ทำรางสวม 33.4x18.4 + สายรัด", False),
 ("• XL4005 43.18x20.8 รู 2 รูทแยง ไม่มีระยะรู", False),
 ("   [หน้า Quartz Components] → รางสวม + สายรัด", False),
 ("• ESP32 บอร์ดขยาย 53.4x68.2 รู Ø3.4 x4", False),
 ("   [โมเดลใน BASE (Assembly)] ต้องเทียบของจริง", False),
 ("• Pi 5 85x56 รู 58x49 [Raspberry Pi]", False),
 ("", False),
 ("ข้อจำกัดที่เช็กแล้ว", True),
 ("• ไม่มีชิ้นไหนอยู่ในบากหลบล้อ (x<37, x>213, y 73-147)", False),
 ("• รางของแต่ละชิ้นอยู่บนชิ้นชั้นบนชิ้นเดียว (ไม่ข้าม y 120)", False),
 ("• ไม่ทับหัวน็อตรอยต่อ (y 124/136) และหัวน็อตเสา", False),
 ("", False),
 ("ผลต่อ CG", True),
 ("• ESP32 25 g ย้ายจาก x 50 → x 185 → CG ไปขวา ~1.5 mm", False),
 ("   (เดิมเยื้องซ้าย 4.2 → เหลือ ~2.7 mm)", False),
]
for i, (t, b) in enumerate(notes):
    s.text(x, 130 + i*24, t, 14, "#000", "start", b)
s.save(os.path.join(os.path.dirname(__file__), "..", "layout", "layout_upper_v4.svg"))
