# autoDrommate — bracket มอเตอร์ 25GA-370 (ตัว L เหล็ก) x2 จาก drawing ที่ Joo ส่ง (2026-11-13)
# เพิ่มลงในแบบที่เปิดอยู่ (รันหลัง BuildFloorV1) แล้ววางในบ่าบนพื้น A
# drawing: กว้าง 26.3, ฐานลึกรวม 32.5, แผ่นตั้งสูง 34, หนา 3.1, แกนมอเตอร์สูง 21 จากใต้ฐาน,
#          แผ่นตั้งรู Ø3.1 ห่าง 17, ฐานรู Ø3.5 x4 ระยะ 16 (กว้าง) x 14 (ลึก) แถวแรกห่างผิวหลังแผ่นตั้ง 7.7, รูกลางฐาน Ø9.9
# ค่าสมมติ: รูกลางแผ่นตั้ง (รับบ่าเกียร์) Ø7, ไม่ทำรัศมีพับ
import math, traceback
import adsk.core
import adsk.fusion

W, D, H, T = 26.3, 32.5, 34.0, 3.1
AXIS_H = 21.0
V_HOLE_D, V_HOLE_PITCH, V_CENTER_D = 3.1, 17.0, 7.0
B_HOLE_D, B_PITCH_Y, B_PITCH_X, B_X0, B_CENTER_D = 3.5, 16.0, 14.0, 7.7, 9.9


def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        design = adsk.fusion.Design.cast(app.activeProduct)
        root = design.rootComponent
        up = design.userParameters

        def p(name, default):
            q = up.itemByName(name)
            return q.value * 10.0 if q else default

        x_in = p('brk_x_in', 33.0)
        ay = p('axle_y', 110.0)
        z0 = p('plate_t', 5.0) - p('pocket_d', 2.0)   # พื้นบ่า

        VS = adsk.core.ValueInput.createByString
        VR = adsk.core.ValueInput.createByReal
        NEW = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
        JOIN = adsk.fusion.FeatureOperations.JoinFeatureOperation
        CUT = adsk.fusion.FeatureOperations.CutFeatureOperation
        POS = adsk.fusion.ExtentDirections.PositiveExtentDirection
        NEG = adsk.fusion.ExtentDirections.NegativeExtentDirection
        M = lambda x, y, z: adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)  # mm → model (cm)

        def ext(comp, sk, dist_mm, op, direction, body=None):
            col = adsk.core.ObjectCollection.create()
            for i in range(sk.profiles.count):
                col.add(sk.profiles.item(i))
            ei = comp.features.extrudeFeatures.createInput(col, op)
            ei.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(VR(dist_mm / 10.0)), direction)
            if body is not None:
                ei.participantBodies = [body]
            return comp.features.extrudeFeatures.add(ei)

        def plane_x(comp, x):
            pi = comp.constructionPlanes.createInput()
            pi.setByOffset(comp.yZConstructionPlane, VR(x / 10.0))
            return comp.constructionPlanes.add(pi)

        def plane_z(comp, z):
            pi = comp.constructionPlanes.createInput()
            pi.setByOffset(comp.xYConstructionPlane, VR(z / 10.0))
            return comp.constructionPlanes.add(pi)

        def build(side):
            # side +1 = ซ้าย (แผ่นตั้งที่ x_in ฐานยื่นไป +X), -1 = ขวา (แผ่นตั้งที่ 250-x_in ฐานยื่นไป -X)
            occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
            c = occ.component
            c.name = 'Motor_Bracket_%s (25GA L)' % ('L' if side > 0 else 'R')
            xf = x_in if side > 0 else 250.0 - x_in        # ผิวนอกแผ่นตั้ง (ฝั่งล้อ)
            y1, y2 = ay - W / 2, ay + W / 2
            # แผ่นตั้ง: โปรไฟล์บนระนาบ x = xf (สี่เหลี่ยม + ครึ่งวงกลมด้านบน)
            sk = c.sketches.add(plane_x(c, xf)); sk.name = 'upright'
            S = lambda y, z: sk.modelToSketchSpace(M(xf, y, z))
            ztop_rect = z0 + H - W / 2
            L = sk.sketchCurves.sketchLines
            L.addByTwoPoints(S(y1, z0), S(y2, z0))
            L.addByTwoPoints(S(y2, z0), S(y2, ztop_rect))
            L.addByTwoPoints(S(y1, ztop_rect), S(y1, z0))
            sk.sketchCurves.sketchArcs.addByThreePoints(S(y2, ztop_rect), S(ay, z0 + H), S(y1, ztop_rect))
            prof = None
            for i in range(sk.profiles.count):
                prof = sk.profiles.item(i)
            ei = c.features.extrudeFeatures.createInput(prof, NEW)
            ei.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(VR(T / 10.0)), POS if side > 0 else NEG)
            body = c.features.extrudeFeatures.add(ei).bodies.item(0)
            body.name = c.name
            # ฐาน
            xb2 = xf + side * D
            sk = c.sketches.add(plane_z(c, z0)); sk.name = 'base'
            sk.sketchCurves.sketchLines.addTwoPointRectangle(
                sk.modelToSketchSpace(M(min(xf, xb2), y1, z0)), sk.modelToSketchSpace(M(max(xf, xb2), y2, z0)))
            ext(c, sk, T, JOIN, POS, body)
            # รูแผ่นตั้ง: 2 รูน็อต + รูกลาง ที่ความสูงแกน
            sk = c.sketches.add(plane_x(c, xf)); sk.name = 'upright holes'
            za = z0 + AXIS_H
            for (yy, d) in ((ay - V_HOLE_PITCH / 2, V_HOLE_D), (ay + V_HOLE_PITCH / 2, V_HOLE_D), (ay, V_CENTER_D)):
                sk.sketchCurves.sketchCircles.addByCenterRadius(sk.modelToSketchSpace(M(xf, yy, za)), d / 20.0)
            ext(c, sk, T, CUT, POS if side > 0 else NEG, body)
            # รูฐาน 4 รู + รูกลาง
            sk = c.sketches.add(plane_z(c, z0 + T)); sk.name = 'base holes'
            xr1 = xf + side * B_X0
            xr2 = xf + side * (B_X0 + B_PITCH_X)
            for xr in (xr1, xr2):
                for yy in (ay - B_PITCH_Y / 2, ay + B_PITCH_Y / 2):
                    sk.sketchCurves.sketchCircles.addByCenterRadius(sk.modelToSketchSpace(M(xr, yy, z0 + T)), B_HOLE_D / 20.0)
            sk.sketchCurves.sketchCircles.addByCenterRadius(
                sk.modelToSketchSpace(M((xr1 + xr2) / 2, ay, z0 + T)), B_CENTER_D / 20.0)
            ext(c, sk, T, CUT, NEG, body)
            # สีเหล็กดำ
            try:
                lib = app.materialLibraries.itemByName('Fusion Appearance Library')
                ap = lib.appearances.itemByName('Paint - Enamel Glossy (Black)')
                if ap:
                    body.appearance = design.appearances.addByCopy(ap, 'bracket black ' + c.name) if design.appearances.itemByName('bracket black ' + c.name) is None else design.appearances.itemByName('bracket black ' + c.name)
            except Exception:
                pass

        build(+1)
        build(-1)
        app.activeViewport.fit()
        if not globals().get('BRIDGE'):
            ui.messageBox('เพิ่ม bracket มอเตอร์ 2 ตัวแล้ว (จาก drawing)\nรูกลางแผ่นตั้ง Ø7 เป็นค่าสมมติ')
    except Exception:
        if ui:
            ui.messageBox('ผิดพลาด:\n{}'.format(traceback.format_exc()))
