"""CG เคส A (2026-11-23): เอา CG v7 (พิมพ์จริง k 0.7/0.8/0.85) แล้วเพิ่ม LiDAR บนเสาท้าย
LiDAR = ของ TurtleBot3 Burger ที่ Joo มี (2026-11-23): LDS-02 131 g, 70 x 90 x 42 mm หรือ LDS-01 <125 g, 69.5 x 95.5 x 39.5 mm [สเปก ROBOTIS]
ใช้ 131 g (หนักกว่า); แนวสแกน ~ +10 mm จาก CG ตัวเครื่อง [สมมติ]
เสา = PETG ท่อ/โครง ~45 g [สมมติ] ตั้งที่ x 125, y 215 (หลังแกนล้อ เหนือแบต) ขึ้นจากฝาบน z 110
ToF ขวา 2 ตัวถอดออก (-2 g, ไม่มีผลต่อ CG)"""
import contextlib, io, os, runpy
with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path(os.path.join(os.path.dirname(__file__), 'cg_v7.py'))
build, report, GROUND = g['build'], g['report'], g['GROUND']
LX, LY, COVER_TOP = 125.0, 215.0, 110.0
for plane in (330.0, 350.0):           # แนวสแกนสูงจากพื้น mm (ต้อง > ยอด Brio OCR ~296 และ < กำแพง 400)
    zl = plane + GROUND - 10.0           # CG ตัว LiDAR (ระบบพิกัด z จากใต้พื้น A)
    zm = (COVER_TOP + (zl - 20.0)) / 2   # CG เสา = กลางระหว่างฝาบนกับใต้ตัว LiDAR
    P = build(0.7, 0.8, 0.85)
    P = [p for p in P if p[0] != 'ToF x4'] + [('ToF x2', 2.0, 125, 5, 20, '[สเปก]'),
         ('LiDAR', 131.0, LX, LY, zl, '[สเปก LDS-02]'), ('เสา LiDAR', 45.0, LX, LY, zm, '[สมมติ]')]
    report(f'เคส A แนวสแกน {plane:.0f} mm', P)

# ชุดคุ้มสุด (2026-11-23, Joo: ไม่ over-engineer): LiDAR วางบนฝาท้ายเลย ไม่มีเสา, ตัด IMU / ToF 4 / Brio นำทาง
P = [p for p in build(0.7, 0.8, 0.85) if p[0] not in ('ToF x4', 'IMU', 'Brio nav')]
P += [('LDS', 131.0, 125, 195, 123 + 13, '[สเปก LDS-02] ก้นหู z 123 (ฝา z110 + แผ่น 3 + บ่า 10)'),
      ('แผ่นยึด LDS', 8.0, 125, 195, 116, '[สมมติ]'), ('TCRT5000 x2', 6.0, 125, 10, 10, '[สมมติ]')]
report('ชุดคุ้มสุด: LDS บนฝาท้าย แนวสแกน ~150 mm', P)
