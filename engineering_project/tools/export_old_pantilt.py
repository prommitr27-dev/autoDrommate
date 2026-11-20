"""ดึง Pan-Tilt หุ่นเก่า (SERVO BASE, SERVO FRAME, SERVO BASE COVER x2) จาก dormmate-robot/BASE_named.step
แล้วย้ายเข้าพิกัด Fusion ของหุ่นใหม่ (mm): X = 125 − x_old, Y_fusion = −y_old − 119.5 → y_robot = y_old + 119.5, Z = z_old + 2
= หมุน 180° รอบแกนตั้ง + เลื่อน → ศูนย์ฐาน (125, y_robot 77), ใต้ฐาน z 110 (บนหลังคาฝา v2)
ใช้: python3 export_old_pantilt.py <BASE_named.step> <out_dir>"""
import sys, os
from OCP.STEPControl import STEPControl_Reader, STEPControl_Writer, STEPControl_AsIs
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SOLID
from OCP.gp import gp_Trsf, gp_Vec, gp_Ax1, gp_Pnt, gp_Dir
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.Interface import Interface_Static

src, out = sys.argv[1], sys.argv[2]
r = STEPControl_Reader(); r.ReadFile(src); r.TransferRoots()
s = r.OneShape(); tr = r.WS().TransferReader()
rot = gp_Trsf(); rot.SetRotation(gp_Ax1(gp_Pnt(0, 0, 0), gp_Dir(0, 0, 1)), 3.141592653589793)
mov = gp_Trsf(); mov.SetTranslation(gp_Vec(125.0, -119.5, 2.0))
t = mov.Multiplied(rot)
names = {'SERVO BASE:1': 'old_pantilt_servo_base', 'SERVO FRAME:1': 'old_pantilt_servo_frame',
         'SERVO BASE COVER:1': 'old_pantilt_base_cover_a', 'SERVO BASE COVER 2:1': 'old_pantilt_base_cover_b'}
e = TopExp_Explorer(s, TopAbs_SOLID)
while e.More():
    so = e.Current(); nm = tr.EntityFromShapeResult(so, 1).Name().ToCString()
    if nm in names:
        sh = BRepBuilderAPI_Transform(so, t, True).Shape()
        Interface_Static.SetCVal_s("write.step.unit", "MM")
        Interface_Static.SetCVal_s("write.step.product.name", names[nm])
        w = STEPControl_Writer(); w.Transfer(sh, STEPControl_AsIs)
        p = os.path.join(out, names[nm] + '.step'); w.Write(p); print(p)
    e.Next()
