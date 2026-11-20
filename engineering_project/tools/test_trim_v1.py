"""ทดสอบชิ้นตกแต่ง v1 + ฝา v2 ในคลาวด์ (OCP): solid เดียว, ปริมาตร, ชนกันเอง/กับของในหุ่น (กล่องประมาณ)"""
import os, sys, itertools
sys.path.insert(0, os.path.dirname(__file__))
from ocp_backend import G, vol, nsolids, load_script
ROOT = os.path.join(os.path.dirname(__file__), '..', '..')
C = load_script(os.path.join(ROOT, 'cad/fusion_scripts/ReshapeCoverV2/ReshapeCoverV2.py')).cover_geometry(G)
T = load_script(os.path.join(ROOT, 'cad/fusion_scripts/AddStyleTrimV1/AddStyleTrimV1.py')).trim_geometry(G)
T.pop('_door_fill')
for k, v in T.items():
    print(f"{k}: {vol(v):.2f} cm3, solids {nsolids(v)}")
print('รวมชิ้นตกแต่ง (ไม่รวมแผงกันมอง) %.1f cm3; แผงกันมอง %.1f' % (
    sum(vol(v) for k, v in T.items() if not k.startswith('Wheel_Liner')), sum(vol(v) for k, v in T.items() if k.startswith('Wheel_Liner'))))
inside = {
    'deck': G.box(25, 10, 45, 225, 245, 49),
    'deck notch L (empty)': None,
    'floor A/B': G.box(25, 0, 0, 225, 246, 5),
    'front rib': G.box(25, 0, 5, 225, 3, 15),
    'skirt corner faces': G.union(G.box(25, 0, 15, 43.5, 2.4, 45), G.box(206.5, 0, 15, 225, 2.4, 45)),
    'skirt side L (y<72, y>148)': G.union(G.box(22.6, 0, 0, 25, 72, 45), G.box(22.6, 148, 0, 25, 250, 45)),
    'skirt side R': G.union(G.box(225, 0, 0, 227.4, 72, 45), G.box(225, 148, 0, 227.4, 250, 45)),
    'skirt rear + door': G.box(25, 246, 0, 225, 250, 45),
    'brush guard (r22-24)': G.inter(G.diff(G.cyl((50, 30, 10), (200, 30, 10), 48), G.cyl((49, 30, 10), (201, 30, 10), 44)), G.box(50, 0, 5.5, 200, 52, 40)),
    'brush head holder': G.box(34.5, 16.5, 0, 48, 43.5, 20),
    'floor A brush-window ribs x44-47/203-206': G.union(G.box(44, 40, 5, 47, 94, 15), G.box(203, 40, 5, 206, 94, 15)),
    'debris tray': G.box(47.5, 51, -6, 202.5, 91.5, 13),
    'bracket plate L': G.box(33, 96.85, 3, 36.1, 123.15, 39),
    'bracket plate R': G.box(213.9, 96.85, 3, 217, 123.15, 39),
    'motor L Ø25': G.cyl((36.1, 110, 25.5), (95, 110, 25.5), 25),
    'motor R Ø25': G.cyl((155, 110, 25.5), (213.9, 110, 25.5), 25),
    'standoffs (32,60) (218,60)': G.union(G.cyl((32, 60, 5), (32, 60, 45), 6.4), G.cyl((218, 60, 5), (218, 60, 45), 6.4)),
    'wheel L': G.cyl((4, 110, 25.5), (33, 110, 25.5), 68),
    'wheel R': G.cyl((217, 110, 25.5), (246, 110, 25.5), 68),
    'Brio nav': G.box(74, 10, 77, 176, 36.5, 104),
    'fan': G.box(42, 232.6, 55, 82, 242.6, 95),
}
allp = dict(T); allp.update(C)
for (a, b) in itertools.combinations(allp, 2):
    c = vol(G.inter(G.copy(allp[a]), G.copy(allp[b]))) * 1000
    if c > 0.01:
        print(f"  CLASH {a} x {b}: {c:.1f} mm3")
for k, v in T.items():
    for n, b in inside.items():
        if b is None:
            continue
        c = vol(G.inter(G.copy(v), G.copy(b))) * 1000
        if c > 0.01:
            print(f"  CLASH {k} x {n}: {c:.1f} mm3")
