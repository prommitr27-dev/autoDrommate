"""ทดสอบเรขาคณิตฝา v2 ในคลาวด์ (OCP): จำนวน solid, ปริมาตร, ชนกับของข้างใน (กล่องประมาณจาก Fusion/เอกสาร)"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from ocp_backend import G, vol, nsolids, load_script
ROOT = os.path.join(os.path.dirname(__file__), '..', '..')
S = load_script(os.path.join(ROOT, 'cad/fusion_scripts/ReshapeCoverV2/ReshapeCoverV2.py'))
P = S.cover_geometry(G)
for k, v in P.items():
    print(f"{k}: {vol(v):.2f} cm3, solids {nsolids(v)}")
# ของข้างใน [Fusion 2026-11-19 ตาม 09; ค่าที่ไม่ได้วัดใส่ [สมมติ]]
inside = {
    'Brio nav': G.box(74, 10, 77, 176, 36.5, 104),
    'buck zone (XL4005 top z63)': G.box(38, 12, 49, 90, 107, 63),
    'ESP32 (top z58.5)': G.box(158, 12, 49, 212, 81, 58.5),
    'Pi5 + cooler [สมมติ top z83]': G.box(30, 150, 49, 115, 206, 83),
    'fan 40x40x10': G.box(42, 232.6, 55, 82, 242.6, 95),
    'E-stop body [สมมติ 40x30x35]': G.box(165, 195, 72.6, 205, 225, 107.6),
    'deck': G.box(25, 10, 45, 225, 245, 49),
    'wheel L (Ø68, x4-33)': G.cyl((4, 110, 25.5), (33, 110, 25.5), 68),
    'wheel R': G.cyl((217, 110, 25.5), (246, 110, 25.5), 68),
}
deck_ok = {'deck'}
for k, v in P.items():
    for n, b in inside.items():
        c = vol(G.inter(G.copy(v), G.copy(b))) * 1000
        if c > 0.01:
            print(f"  CLASH {k} x {n}: {c:.1f} mm3" + (" (สลักลงรูชั้นบน: ตั้งใจ ถ้าเท่ากับปริมาตรสลัก)" if n in deck_ok else ""))
import math
print('ปริมาตรสลัก 2 ต้น = %.1f mm3' % (2 * math.pi * (S.PEG_D / 2) ** 2 * S.PEG_L))
