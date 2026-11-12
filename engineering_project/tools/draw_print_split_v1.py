"""ผังแบ่งชิ้นพิมพ์ v1 (2026-11-13) กรอบพิมพ์ 200x200x200 เผื่อขอบ → 190"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from svgkit import SVG
S = 2
s = SVG(1820, 900)
s.text(30, 34, "autoDrommate — ผังแบ่งชิ้นพิมพ์ 3D v1 (ทุกชิ้น ≤ 190 mm, กรอบพิมพ์ 200 x 200 x 200)", 20, bold=True)
s.text(30, 58, "เส้นแดงหนา = รอยต่อ · แถบเหลือง = ลิ้น/ร่องซ้อนทับ 20 mm · จุดดำ = น็อต M3 + เม็ดฝังร้อน (heat-set insert) · วงเขียว = หมุดจัดแนว", 13, "#555")
def panel(ox, oy, title):
    s.add(f'<g transform="translate({ox},{oy})">'); s.text(0, -26, title, 16, bold=True)
    s.add(f'<rect x="0" y="0" width="{250*S}" height="{250*S}" fill="none" stroke="#aaa" stroke-width="1.5" stroke-dasharray="6,4" rx="{30*S}"/>')
    s.text(125*S, -10, "▲ หน้า (กรอบเทา = ขอบนอก 250 x 250)", 11, "#555", "middle")
def plate(x, y, w, h, lines, fill):
    s.box(x*S, y*S, w*S, h*S, lines, fill, 12, rx=4)
def seam(x1, y1, x2, y2):
    s.add(f'<line x1="{x1*S}" y1="{y1*S}" x2="{x2*S}" y2="{y2*S}" stroke="#c0392b" stroke-width="4"/>')
def lap(x, y, w, h):
    s.add(f'<rect x="{x*S}" y="{y*S}" width="{w*S}" height="{h*S}" fill="#f9e79f" fill-opacity="0.7"/>')
def bolt(x, y): s.add(f'<circle cx="{x*S}" cy="{y*S}" r="4" fill="#222"/>')
def pin(x, y): s.add(f'<circle cx="{x*S}" cy="{y*S}" r="6" fill="none" stroke="#239b56" stroke-width="2.5"/>')

panel(40, 140, "1) พื้น (2 ชิ้น)")
plate(30, 0, 190, 190, ["พื้น A 190 x 190", "แปรง · ถัง · มอเตอร์ 2 ตัว · MDD3A", "", "bracket มอเตอร์ทั้ง 2 อยู่ชิ้นเดียว", "→ ไม่มีรอยต่อระหว่างล้อ (กันล้อแบะ)"], "#e8f1fb")
plate(30, 190, 190, 60, ["พื้น B 190 x 60 · ช่องแบต + ล้อประคอง"], "#fdebd0")
lap(30, 180, 190, 20); seam(30, 190, 220, 190)
for x in (50, 95, 155, 200): bolt(x, 184); bolt(x, 196)
pin(72, 190); pin(178, 190)
for yy in (77.5,):
    s.add(f'<rect x="0" y="{yy*S}" width="{27*S}" height="{65*S}" fill="#555"/><rect x="{223*S}" y="{yy*S}" width="{27*S}" height="{65*S}" fill="#555"/>')
s.add(f'<rect x="{30*S}" y="{97*S}" width="{26*S}" height="{26*S}" fill="none" stroke="#1f3b73" stroke-width="2.5"/><rect x="{194*S}" y="{97*S}" width="{26*S}" height="{26*S}" fill="none" stroke="#1f3b73" stroke-width="2.5"/>')
s.text(125*S, 136*S, "กรอบน้ำเงิน = บ่ากัน bracket หมุน (pocket)", 10, "#1f3b73", "middle")
s.text(125*S, 262*S, "ด้านข้างนอก x 0-30 = ซุ้มล้อ เป็นส่วนของเปลือก", 11, "#555", "middle")
s.add('</g>')

panel(640, 140, "2) ชั้นบน (2 ชิ้น)")
plate(30, 10, 190, 120, ["ชั้นบน หน้า 190 x 120", "ESP32 · buck x4 · Pan-Tilt · รางสาย"], "#e8f1fb")
plate(30, 130, 190, 115, ["ชั้นบน ท้าย 190 x 115", "Pi 5 · พัดลม · เสา LiDAR · ปุ่มฉุกเฉิน"], "#fdebd0")
lap(30, 120, 190, 20); seam(30, 130, 220, 130)
for x in (50, 95, 155, 200): bolt(x, 124); bolt(x, 136)
pin(72, 130); pin(178, 130)
s.text(125*S, 262*S, "อุปกรณ์ใน layout v3 ขยับเข้ากลาง ~10 mm ให้อยู่ใน x 30-220", 11, "#c0392b", "middle")
s.add('</g>')

panel(1240, 140, "3) เปลือก + หลังคา (7 ชิ้น)")
for (x, y, w, h, n) in [(0, 0, 125, 150, "มุมหน้าซ้าย"), (125, 0, 125, 150, "มุมหน้าขวา"), (0, 150, 125, 100, "มุมท้ายซ้าย"), (125, 150, 125, 100, "มุมท้ายขวา")]:
    s.box(x*S, y*S, w*S, h*S, [n, f"{w} x {h} x 110"], "#f4f6fa", 11, rx=4)
plate(30, 30, 190, 190, ["หลังคา 190 x 190", "(ถอดได้ ทั้งชิ้น)"], "#d6eaf8")
s.add(f'<rect x="{65*S}" y="{238*S}" width="{120*S}" height="{12*S}" fill="#f0a050" stroke="#333"/>')
s.text(125*S, 247*S, "ฝาช่องแบต", 10, anchor="middle")
seam(125, 0, 125, 30); seam(125, 220, 125, 238); seam(0, 150, 30, 150); seam(220, 150, 250, 150)
s.text(125*S, 262*S, "รอยต่อตรงกลางหน้า/ท้าย + หลังซุ้มล้อ = ตำแหน่งเส้นแบ่งแผงแบบรถยนต์", 11, "#555", "middle")
s.add('</g>')

notes = [
    "• ชิ้นทั้งหมด 11 ชิ้น (พื้น 2, ชั้นบน 2, เปลือกมุม 4, หลังคา 1, ฝาแบต 1 + ชิ้นย่อยเช่นที่ยึด ToF) · ด้านยาวสุด 190 mm = พอดีกรอบเผื่อขอบ ถ้าเครื่องพิมพ์เต็ม 200 ได้จะเหลือ 10 mm",
    "• รอยต่อพื้น A/B: แรงดัดตอนกระแทก x3 = 0.37 N·m → σ 0.74 MPa ในแผ่น 4 mm (SF ≈ 20) · น็อต M3 8 ตัว รับ ~6 N/ตัว จากที่รูรับได้ ~180 N → ความแข็งแรงไม่ใช่ปัญหา",
    "• ปัญหาจริงคือ 'ความตรง': รู M3 หลวม 0.4 mm ทำล้อเอียงได้ 1.35° (เกิน 1° ของ R-P06) → bracket ต้องนั่งในบ่า (pocket) + หมุดจัดแนว ไม่พึ่งน็อตอย่างเดียว",
    "• ทุกรอยต่อ: ลิ้น/ร่องซ้อน 20 mm + หมุดจัดแนว 2 ตัว + เม็ดฝังร้อน M3 (ขันซ้ำได้ ถอดง่าย) · ค่าเผื่อ (clearance) ต้องพิมพ์ชิ้นทดสอบก่อน",
]
for i, t in enumerate(notes): s.text(40, 760 + i*26, t, 13)
s.save(os.path.join(os.path.dirname(__file__), "..", "print", "print_split_v1.svg")); print("ok")
