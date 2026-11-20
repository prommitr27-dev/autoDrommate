"""ฉากเรนเดอร์หุ่นทั้งคันหลังแก้ฝา v2 + ชิ้นตกแต่ง + Pan-Tilt หุ่นเก่า (เรขาคณิตจริงจากสคริปต์ Fusion ผ่าน OCP; ส่วนล่างเป็นบล็อกประมาณ)
python3 render_v2_full.py scene.json  → node render_shell_v2.js scene.json out/"""
import os, sys, glob, json
sys.path.insert(0, os.path.dirname(__file__))
from ocp_backend import G, load_script
import draw_shell_v2_concepts as D
from OCP.STEPControl import STEPControl_Reader
from OCP.gp import gp_GTrsf, gp_Mat
from OCP.BRepBuilderAPI import BRepBuilderAPI_GTransform
ROOT = os.path.join(os.path.dirname(__file__), '..', '..')
C = load_script(os.path.join(ROOT, 'cad/fusion_scripts/ReshapeCoverV2/ReshapeCoverV2.py')).cover_geometry(G)
T = load_script(os.path.join(ROOT, 'cad/fusion_scripts/AddStyleTrimV1/AddStyleTrimV1.py')).trim_geometry(G)
T.pop('_door_fill')


def rd(f):
    r = STEPControl_Reader(); r.ReadFile(f); r.TransferRoots()
    g = gp_GTrsf(); g.SetVectorialPart(gp_Mat(1, 0, 0, 0, -1, 0, 0, 0, 1))
    return BRepBuilderAPI_GTransform(r.OneShape(), g, True).Shape()


WH, DK, BL, LED = D.WHITE, D.DARK, D.BLUE, D.LED
parts = [p for p in D.lower_body(WH)]
parts += [(w, D.TYRE) for w in D.wheels()] + [(h, (0.5, 0.5, 0.52)) for h in D.hubs()]
parts += [(C['Cover_Front'], WH), (C['Cover_Rear'], WH)]
col = {'Face_Plate': DK, 'Eye_L': LED, 'Eye_R': LED, 'Front_Grille': DK, 'Fender_L': DK, 'Fender_R': DK,
       'Wheel_Liner_L': DK, 'Wheel_Liner_R': DK, 'Fan_Cover': DK, 'Stripe_L': BL, 'Stripe_R': BL}
parts += [(v, col[k]) for k, v in T.items()]
for f in sorted(glob.glob(os.path.join(ROOT, 'cad/reference/old_pantilt_*.step'))):
    parts.append((rd(f), (0.30, 0.32, 0.36)))
cx, cy = 125.5, 79.0
parts += [(G.box(cx - 27, cy - 9.85, 178, cx + 27, cy + 9.85, 180.5), (0.08, 0.08, 0.09)),
          (G.box(cx - 20.35, cy - 9.85, 180.5, cx + 20.35, cy + 9.85, 194.9), (0.08, 0.08, 0.09)),
          (G.box(cx - 30, cy - 25, 199, cx + 30, cy + 25, 259), (0.55, 0.58, 0.62)),
          (G.box(cx - 51, cy - 13.25, 259, cx + 51, cy + 13.25, 286), D.GLASS),
          (G.cyl((cx, cy - 13.25, 272.5), (cx, cy - 14.5, 272.5), 14), (0.2, 0.25, 0.35)),
          (G.cyl((185, 210, 110), (185, 210, 114), 30), (0.95, 0.80, 0.10)),
          (G.cyl((185, 210, 114), (185, 210, 122), 24), (0.85, 0.08, 0.08))]
parts += D.brio_nav(4.6)
D.export([('v2full', parts)], sys.argv[1] if len(sys.argv) > 1 else 'scene_v2.json')
