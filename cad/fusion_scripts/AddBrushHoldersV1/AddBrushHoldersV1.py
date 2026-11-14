# autoDrommate — ตัวรับหัวแปรง (ช่องสวม) + ตัวยึดมอเตอร์แปรง N20 + บาก/รูในพื้น A  (คำนวณ 07 §19)
# หัวลูกปืน 25 x 25 หนา 10 ตามแนวแกน [Joo 2026-11-14], แกนแปรง y 30, z 10 → หัวกิน y 17.5–42.5, z −2.5..22.5, x 39–49
# ตัวรับหัว = ชิ้นแยก กล่องเปิดบน (สวมหัวลงจากด้านบน) ห้อยผ่านบากในรางซ้าย หน้าแปลนวางบนผิวพื้น + M3 x2
# ตัวยึด N20 = อุโมงค์ 12.2 x 10.2 (N20 หน้าตัด 12 x 10 มาตรฐาน) บนรางขวา ยื่นเลยขอบพื้น + M3 x2
import traceback
import adsk.core
import adsk.fusion

FLOOR_T, CLR, WALL = 5.0, 0.2, 3.0
AX_Y, AX_Z = 30.0, 10.0
HEAD = (39.0, 49.0, 25.0, 25.0)            # x0, x1, กว้าง Y, สูง Z
BOT_T = 1.8                                 # ก้นกล่อง → ต่ำสุด z −4.5 (ห่างดิน 5.5)
FL_T = 3.0                                  # หน้าแปลนหนา
HEAD_BOLTS = [(31.0, 22.0), (31.0, 38.0)]
N20_X0, N20_X1, N20_W, N20_H = 210.0, 236.0, 12.0, 10.0
MOT_BOLTS = [(216.0, 17.5), (216.0, 42.5)]
BOLT_D, CSK_D, CSK_DEPTH = 3.2, 6.3, 1.5


def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        design = adsk.fusion.Design.cast(app.activeProduct)
        root = design.rootComponent
        VR = adsk.core.ValueInput.createByReal
        CUT = adsk.fusion.FeatureOperations.CutFeatureOperation
        POS = adsk.fusion.ExtentDirections.PositiveExtentDirection
        M = lambda x, y, z: adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)
        tb = adsk.fusion.TemporaryBRepManager.get()
        UNI = adsk.fusion.BooleanTypes.UnionBooleanType
        DIF = adsk.fusion.BooleanTypes.DifferenceBooleanType
        comp = body = None
        for occ in root.allOccurrences:
            b = occ.component.bRepBodies.itemByName('Floor_A')
            if b:
                comp, body = occ.component, b
        if comp is None:
            raise RuntimeError('ไม่พบ Floor_A')

        def box(x0, y0, z0, x1, y1, z1):
            obb = adsk.core.OrientedBoundingBox3D.create(
                M((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), adsk.core.Vector3D.create(1, 0, 0), adsk.core.Vector3D.create(0, 1, 0),
                abs(x1 - x0) / 10.0, abs(y1 - y0) / 10.0, abs(z1 - z0) / 10.0)
            return tb.createBox(obb)

        def cyl(x, y, z0, z1, d):
            return tb.createCylinderOrCone(M(x, y, z0), d / 20.0, M(x, y, z1), d / 20.0)

        def zplane(c, z):
            if z == 0:
                return c.xYConstructionPlane
            pi = c.constructionPlanes.createInput()
            pi.setByOffset(c.xYConstructionPlane, VR(z / 10.0))
            return c.constructionPlanes.add(pi)

        def cut(name, z, h, rects=(), circles=(), taper=None):
            sk = comp.sketches.add(zplane(comp, z))
            sk.name = name
            for (x0, y0, x1, y1) in rects:
                sk.sketchCurves.sketchLines.addTwoPointRectangle(sk.modelToSketchSpace(M(x0, y0, z)), sk.modelToSketchSpace(M(x1, y1, z)))
            for (x, y, d) in circles:
                sk.sketchCurves.sketchCircles.addByCenterRadius(sk.modelToSketchSpace(M(x, y, z)), d / 20.0)
            col = adsk.core.ObjectCollection.create()
            for i in range(sk.profiles.count):
                col.add(sk.profiles.item(i))
            ei = comp.features.extrudeFeatures.createInput(col, CUT)
            d = adsk.fusion.DistanceExtentDefinition.create(VR(h / 10.0))
            if taper is None:
                ei.setOneSideExtent(d, POS)
            else:
                ei.setOneSideExtent(d, POS, VR(taper))
            ei.participantBodies = [body]
            comp.features.extrudeFeatures.add(ei)

        # ---- ขนาดกล่องรับหัว ----
        hx0, hx1 = HEAD[0] - CLR, HEAD[1] + CLR
        hy0, hy1 = AX_Y - HEAD[2] / 2 - CLR, AX_Y + HEAD[2] / 2 + CLR
        hz0, hz1 = AX_Z - HEAD[3] / 2 - CLR, AX_Z + HEAD[3] / 2
        ox0, oy0, oy1, oz0 = hx0 - WALL, hy0 - WALL, hy1 + WALL, hz0 - BOT_T
        # 1) พื้น A: บากรางซ้ายให้กล่องห้อยผ่าน (ตัดซี่ที่ทับด้วย) + รูน็อต + หัวจมใต้พื้น
        cut('brush head holder notch', 0.0, 15.0, rects=[(ox0 - CLR, oy0 - CLR, 47.0, oy1 + CLR)])
        pts = HEAD_BOLTS + MOT_BOLTS
        cut('brush holder bolt holes', 0.0, FLOOR_T, circles=[(x, y, BOLT_D) for (x, y) in pts])
        cut('brush holder countersinks', 0.0, CSK_DEPTH, circles=[(x, y, CSK_D) for (x, y) in pts], taper=-0.785398)

        # 2) ตัวรับหัว (ชิ้นแยก)
        h = box(ox0, oy0, oz0, hx1, oy1, hz1)
        tb.booleanOperation(h, box(hx0, hy0, hz0, hx1 + 1, hy1, hz1 + 1), DIF)            # ช่องสวม เปิดบน + เปิดด้านแปรง
        tb.booleanOperation(h, box(26.0, oy0, FLOOR_T, ox0, oy1, FLOOR_T + FL_T), UNI)    # หน้าแปลนบนผิวพื้น
        for (x, y) in HEAD_BOLTS:
            tb.booleanOperation(h, cyl(x, y, FLOOR_T - 1, FLOOR_T + FL_T + 1, BOLT_D), DIF)
        # 3) ตัวยึด N20 (ชิ้นแยก): อุโมงค์ + ฐานใต้ส่วนยื่น + หน้าแปลน
        my0, my1 = AX_Y - N20_W / 2 - CLR, AX_Y + N20_W / 2 + CLR
        mz1 = FLOOR_T + N20_H + CLR
        mx0, mx1 = 207.0, N20_X1 + CLR + 1.8
        m = box(mx0, my0 - WALL, FLOOR_T, mx1, my1 + WALL, mz1 + WALL)
        tb.booleanOperation(m, box(225.0 + CLR, my0 - WALL, 2.0, mx1, my1 + WALL, FLOOR_T), UNI)          # ฐานใต้ส่วนยื่นเลยขอบพื้น
        tb.booleanOperation(m, box(mx0 - 1, my0, FLOOR_T, N20_X1 + CLR, my1, mz1), DIF)                   # อุโมงค์มอเตอร์ (เปิดด้านแปรง)
        tb.booleanOperation(m, box(N20_X1, AX_Y - 3, FLOOR_T, mx1 + 1, AX_Y + 3, mz1), DIF)               # ร่องสายไฟที่ปลายนอก
        for (x, y) in MOT_BOLTS:
            ya, yb = (y - 4.5, my0 - WALL) if y < AX_Y else (my1 + WALL, y + 4.5)
            tb.booleanOperation(m, box(mx0, ya, FLOOR_T, 225.0, yb, FLOOR_T + FL_T), UNI)
            tb.booleanOperation(m, cyl(x, y, FLOOR_T - 1, FLOOR_T + FL_T + 1, BOLT_D), DIF)

        for nm, solid in (('Brush_Head_Holder', h), ('Brush_Motor_Holder_N20', m)):
            occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
            c = occ.component
            c.name = nm
            bf = c.features.baseFeatures.add()
            bf.startEdit()
            nb = c.bRepBodies.add(solid, bf)
            nb.name = nm
            bf.finishEdit()
            try:
                occ.isGrounded = True
            except Exception:
                pass
        note = ''
        try:
            # 4) ปรับหัวจำลองเดิม (5 mm) เป็น 25 x 25 x 10 — ลบตัวเก่าด้วย Remove แล้วเพิ่มใน base feature ใหม่ (finishEdit เสมอ)
            for occ in root.occurrences:
                if occ.component.name.startswith('Brush D40x150'):
                    c = occ.component
                    old = c.bRepBodies.itemByName('square cap 10x10')
                    if old:
                        c.features.removeFeatures.add(old)
                    bf = c.features.baseFeatures.add()
                    bf.startEdit()
                    try:
                        nb = c.bRepBodies.add(box(HEAD[0], AX_Y - 12.5, AX_Z - 12.5, HEAD[1], AX_Y + 12.5, AX_Z + 12.5), bf)
                        nb.name = 'bearing head 25x25x10'
                    finally:
                        bf.finishEdit()
        except Exception as e:
            note = '\n(แก้หัวจำลองไม่ได้: %s)' % e
        try:
            design.activateRootComponent()
        except Exception:
            pass
        if not globals().get('BRIDGE'):
            ui.messageBox('เพิ่มตัวรับหัวแปรง + ตัวยึด N20 + บาก/รูในพื้น A แล้ว\nกล่องรับหัวต่ำสุด z = %.1f (ดิน −10)' % oz0 + note)
    except Exception:
        if ui:
            ui.messageBox('ผิดพลาด:\n{}'.format(traceback.format_exc()))
