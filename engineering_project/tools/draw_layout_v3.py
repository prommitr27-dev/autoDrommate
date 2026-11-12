"""layout v3 (2026-11-13): MDD3A ขนาดจริง 84.5x62, พัดลมเป่าลมเข้า + ทางลม, buck อยู่ในทางลม"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from svgkit import SVG
S = 2  # px ต่อ mm
s = SVG(1820, 1060)
s.text(30, 34, "autoDrommate — ผังจัดวางอุปกรณ์ v3 (25 x 25 cm, ร่างแนวคิด ไม่ใช่แบบผลิต)", 20, bold=True)
s.text(30, 58, "หน่วย mm · สเกล 1 mm = 2 px · เปลี่ยนจาก v2: MDD3A ขนาดจริง 84.5 x 62 · ย้าย XL4005 ขึ้นชั้นบนในทางลม · เพิ่มพัดลม 40 mm + ทางลม · แบตถอยหลัง 10 mm", 13, "#c0392b")

def panel(ox, oy, title):
    s.add(f'<g transform="translate({ox},{oy})">')
    s.text(0, -26, title, 16, bold=True)
    s.add(f'<rect x="0" y="0" width="{250*S}" height="{250*S}" fill="#f4f6fa" stroke="#1f3b73" stroke-width="3" rx="{30*S}"/>')
    s.text(125*S, -10, "▲ หน้า", 12, anchor="middle", bold=True)
def part(x, y, w, h, lines, fill, fs=10, tc="#000", dash=False, stroke="#333"):
    s.box(x*S, y*S, w*S, h*S, lines, fill, fs, tc, dash, stroke, rx=3)
def end(): s.add('</g>')

# 1) ชั้นล่าง
panel(40, 140, "1) มุมบน ชั้นล่าง (ส่วนกำลัง: มอเตอร์ ไดรเวอร์ แบต)")
part(45, 10, 160, 40, ["แปรงเดิม 160 x ⌀40"], "#9aa5b8", 11)
part(207, 20, 24, 12, ["มอเตอร์"], "#c9b38a", 8)
part(40, 54, 170, 38, ["ถังขยะ ~170 x 38"], "#d8e3d0", 11)
part(0, 77.5, 27, 65, [], "#555")
part(223, 77.5, 27, 65, [], "#555")
part(28, 97.5, 80, 25, ["GA370 6V 220rpm"], "#e0b26b", 10)
part(142, 97.5, 80, 25, ["GA370 6V 220rpm"], "#e0b26b", 10)
part(113, 102, 24, 16, ["IMU"], "none", 8, dash=True)
part(82.75, 126, 84.5, 62, ["MDD3A", "84.5 x 62 [สเปก]", "สายมอเตอร์สั้น"], "#cfe2f3", 10)
part(178, 150, 22, 16, ["MOSFET", "แปรง"], "#e8daef", 7)
part(72, 192, 106, 34, ["LiPo 3S 2200", "~106 x 34 x 25"], "#f0a050", 11)
part(66, 189, 118, 40, [], "none", dash=True, stroke="#c0392b")
s.text(125*S, 238*S, "ฝาช่องแบต (ท้าย) · ล้อประคองใต้พื้น y=236", 10, "#c0392b", "middle")
s.add(f'<line x1="0" y1="{110*S}" x2="{250*S}" y2="{110*S}" stroke="#c0392b" stroke-width="1" stroke-dasharray="4,3"/>')
s.text(250*S - 4, 110*S - 4, "เพลาล้อ y=110", 10, "#c0392b", "end")
for (x, y, w, h) in [(70, 0, 22, 8), (158, 0, 22, 8), (0, 40, 8, 22), (242, 40, 8, 22), (0, 170, 8, 22), (242, 170, 8, 22)]:
    part(x, y, w, h, [], "#7d3c98")
s.text(125*S, 254*S, "ม่วง = ที่ยึด ToF 6 จุด (ใส่จริง 2-4 ตัว)", 11, "#7d3c98", "middle")
end()

# 2) ชั้นบน
panel(620, 140, "2) มุมบน ชั้นบน (อิเล็กทรอนิกส์ + ทางลม)")
s.add(f'<path d="M {50*S} {222*S} C {40*S} {180*S}, {40*S} {140*S}, {50*S} {100*S} S {50*S} {40*S}, {12*S} {30*S}" fill="none" stroke="#2e86c1" stroke-width="10" stroke-opacity="0.18"/>')
part(20, 14, 60, 52, ["ESP32", "+ บอร์ดขยาย"], "#9fc5e8", 10)
part(20, 85, 43, 21, ["XL4005 6V"], "#f9d77e", 8)
part(65, 70, 17, 11, ["360"], "#f9d77e", 7)
part(20, 112, 30, 18, ["560 Pi"], "#f9d77e", 7)
part(55, 112, 30, 18, ["560 servo"], "#f9d77e", 7)
part(20, 140, 85, 56, ["Pi 5 + cooler", "85 x 56"], "#9fd59f", 11)
part(35, 205, 40, 40, ["พัดลม", "40 mm"], "#d6eaf8", 9, stroke="#2e86c1")
part(95, 72, 60, 40, ["Pan-Tilt kit"], "#666", 9, "white")
part(74, 87, 102, 10, [], "#222")
part(165, 14, 65, 46, ["รางสาย +", "ขั้วต่อถอดได้"], "#eee", 9, dash=True)
part(112, 192, 26, 26, ["เสา", "LiDAR"], "none", 8, "#8e44ad", True, "#8e44ad")
part(180, 190, 40, 40, ["ปุ่ม", "ฉุกเฉิน"], "#fadbd8", 9, "#922b21")
s.text(32*S, 262*S, "ลมเข้า (สูง ห่างแปรง + ตะแกรง)", 10, "#2e86c1", "start")
part(0, 18, 8, 40, [], "#aed6f1", stroke="#2e86c1")
s.text(10*S, 75*S, "ลมออก ↖", 10, "#2e86c1")
s.text(165*S, 120*S, "พื้นที่ว่าง: เดินสาย /", 10, "#777")
s.text(165*S, 128*S, "ชดเชยน้ำหนักซ้าย-ขวา", 10, "#777")
end()

# 3) มุมข้าง
ox, oy = 1190, 200
s.add(f'<g transform="translate({ox},{oy})">')
s.text(0, -110, "3) มุมข้าง (ทางลม)", 16, bold=True)
s.text(175*S, 50*S, "LiDAR สูง ~260-300 mm", 10, "#8e44ad", "end")
s.add(f'<line x1="-10" y1="{330*S}" x2="{262*S}" y2="{330*S}" stroke="#333" stroke-width="2"/>')
s.add(f'<path d="M {6*S} {320*S} L 0 {270*S} Q {8*S} {225*S} {45*S} {215*S} L {215*S} {212*S} Q {250*S} {215*S} {250*S} {240*S} L {250*S} {320*S} Z" fill="#f4f6fa" stroke="#1f3b73" stroke-width="3"/>')
s.add(f'<circle cx="{30*S}" cy="{310*S}" r="{20*S}" fill="#9aa5b8" stroke="#333"/>')
s.text(30*S, 310*S + 4, "แปรง", 10, anchor="middle")
s.add(f'<circle cx="{110*S}" cy="{297.5*S}" r="{32.5*S}" fill="#555" stroke="#222"/>')
s.text(110*S, 297.5*S + 4, "ล้อ 65", 10, "white", "middle")
s.add(f'<circle cx="{236*S}" cy="{322*S}" r="{8*S}" fill="#999"/>')
part(192, 288, 34, 25, ["แบต"], "#f0a050", 10)
part(126, 292, 62, 14, ["MDD3A"], "#cfe2f3", 9)
part(15, 250, 230, 4, [], "#bbb")
part(140, 232, 56, 16, ["Pi 5"], "#9fd59f", 9)
part(85, 238, 30, 10, ["buck"], "#f9d77e", 8)
part(20, 236, 46, 12, ["ESP32"], "#9fc5e8", 8)
part(232, 220, 12, 30, [], "#d6eaf8", stroke="#2e86c1")
s.add(f'<path d="M {230*S} {240*S} C {180*S} {228*S}, {80*S} {228*S}, {14*S} {244*S}" fill="none" stroke="#2e86c1" stroke-width="3" stroke-dasharray="8,5" marker-end="url(#a1f618d)"/>')
s.text(125*S, 222*S - 4, "ลมจากพัดลมท้าย → Pi → buck → ESP32 → ออกช่องหน้าบน", 10, "#2e86c1", "middle")
part(72, 145, 40, 67, ["Pan", "Tilt"], "#666", 10, "white")
part(65, 118, 54, 27, ["Brio"], "#222", 10, "white")
part(199, 70, 12, 142, [], "#bbb")
part(179, 30, 52, 40, ["LiDAR"], "none", 11, "#8e44ad", True, "#8e44ad")
s.add(f'<line x1="{-5*S}" y1="{-70*S}" x2="{262*S}" y2="{-70*S}" stroke="#aaa" stroke-dasharray="8,6"/>')
s.text(262*S, -70*S - 6, "กำแพงสนาม 400 mm", 9, "#777", "end")
s.text(0, 344*S, "◀ หน้า", 12, anchor="middle", bold=True)
s.add('</g>')

notes = [
    "• CG (tools/cg_v3.py): เคส B 2.01 kg CG หลังเพลา 13.4 mm (ล้อขับรับ 89%) · เคส A 2.18 kg หลังเพลา 19.8 mm (84%) · เยื้องซ้าย ~4.6 mm (ซ้าย/ขวา ≈ 52/48)",
    "• ห้ามเบรกแรงเกิน ~1.6 m/s² (CG สูง ~80 mm สมมติ) ไม่งั้นท้ายยกหน้าทิ่ม → เฟิร์มแวร์จำกัดการหน่วง ≤ 1 m/s² (หยุดจาก 0.2 m/s ใน 0.2 s ระยะ 2 cm)",
    "• MDD3A อยู่ชั้นล่างติดมอเตอร์ (สายมอเตอร์สั้น ไม่ต้องฮีตซิงก์) · XL4005 + MINI560 x2 + Mini360 อยู่ชั้นบนในทางลม · ลมเข้าท้ายบน ห่างแปรงที่หน้า",
    "• ค่าน้ำหนักส่วนใหญ่ [สมมติ] โดยเฉพาะโครง 1 kg → ต้องแทนด้วย Mass Properties จาก SolidWorks",
]
for i, t in enumerate(notes):
    s.text(40, 930 + i * 24, t, 13)
s.save(os.path.join(os.path.dirname(__file__), "..", "layout", "layout_draft_v3.svg"))
print("ok")
