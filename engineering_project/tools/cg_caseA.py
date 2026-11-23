"""CG เคส A (2026-11-23): เอา CG v7 (พิมพ์จริง k 0.7/0.8/0.85) แล้วเพิ่ม LiDAR บนเสาท้าย
LiDAR = RPLIDAR A1 [สมมติ รุ่น: Joo ยังไม่บอกรุ่น] 170 g [สเปก Slamtec A1M8], ตัวเครื่องสูง ~55 mm, แนวสแกน ~ +15 mm จาก CG ตัวเครื่อง
เสา = PETG ท่อ/โครง ~45 g [สมมติ] ตั้งที่ x 125, y 215 (หลังแกนล้อ เหนือแบต) ขึ้นจากฝาบน z 110
ToF ขวา 2 ตัวถอดออก (-2 g, ไม่มีผลต่อ CG)"""
import contextlib, io, os, runpy
with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path(os.path.join(os.path.dirname(__file__), 'cg_v7.py'))
build, report, GROUND = g['build'], g['report'], g['GROUND']
LX, LY, COVER_TOP = 125.0, 215.0, 110.0
for plane in (330.0, 350.0):           # แนวสแกนสูงจากพื้น mm (ต้อง > ยอด Brio OCR ~296 และ < กำแพง 400)
    zl = plane + GROUND - 15.0           # CG ตัว LiDAR (ระบบพิกัด z จากใต้พื้น A)
    zm = (COVER_TOP + (zl - 27.0)) / 2   # CG เสา = กลางระหว่างฝาบนกับใต้ตัว LiDAR
    P = build(0.7, 0.8, 0.85)
    P = [p for p in P if p[0] != 'ToF x4'] + [('ToF x2', 2.0, 125, 5, 20, '[สเปก]'),
         ('LiDAR', 170.0, LX, LY, zl, '[สมมติ รุ่น A1]'), ('เสา LiDAR', 45.0, LX, LY, zm, '[สมมติ]')]
    report(f'เคส A แนวสแกน {plane:.0f} mm', P)
