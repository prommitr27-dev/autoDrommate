# autoDrommate — ฐานล้อประคอง CY-15A บนพื้น B + ยกแบตขึ้นวางบนแท่น (แบตเลื่อนออกท้ายได้ ผ่านเหนือล้อประคอง)
# ขนาด CY-15A วัดจากไฟล์ Fusion "ball castor CY 15A" [จริง จากโมเดล 2026-11-13]:
#   หน้าแปลน 50 x 35 หนา 0.8, รู Ø4 ห่าง 40, ถ้วย Ø27 ลึก 16, ลูกบอล Ø15.88, ผิวยึด→ก้นลูกบอล 21.0
# พื้นล่าง z=0 สูงจากดิน 10 (ล้อ Ø68, แกน z 24) → ผิวยึดต้องอยู่ z = 21 - 10 = 11
import traceback
import adsk.core
import adsk.fusion

GROUND_CLR = 10.0
CAST_H = 21.0                       # ผิวยึด→ก้นลูกบอล [จริง]
SEAT_Z = CAST_H - GROUND_CLR        # 11
FL_X, FL_Y, FL_T = 50.0, 35.0, 0.8  # หน้าแปลน (50 ตาม X)
HOLE_PITCH = 40.0
CUP_D, CUP_H = 27.0, 16.0
BALL_D, BALL_CZ = 15.88, 13.06      # ศูนย์ลูกบอลต่ำกว่าผิวยึด 13.06
CX, CY = 125.0, 230.0               # ศูนย์ล้อประคอง (กลางหุ่น, ห่างหน้า 230)
CLR = 0.5                           # ช่องว่างรอบหน้าแปลนข้างละ
CUP_HOLE_D = 29.0                   # ถ้วย 27 + 1 ต่อข้าง
INSERT_D, INSERT_L = 5.6, 8.0       # เม็ดฝังร้อน M4 [สมมติ: เช็กขนาดยี่ห้อที่ซื้อ]
BED_X0, BED_X1 = 69.0, 181.0        # ระหว่างผนังช่องแบต
BED_Y0, BED_Y1 = 189.0, 250.0
BED_TOP = 15.0                      # หัวน็อต M4 หัวกลม (สูง ~2.2) บนหน้าแปลน → z 14.0 < 15
FLOOR_T = 5.0
WALL_T, OLD_WALL_TOP, WALL_ADD = 3.0, 20.0, 10.0   # ผนังเดิมสูงถึง z20 → เติมถึง z30 (สูงจากแท่น 15 เท่าเดิม)
IN_X0, IN_X1, IN_Y0, IN_Y1 = 69.0, 181.0, 189.0, 229.0


def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        design = adsk.fusion.Design.cast(app.activeProduct)
        root = design.rootComponent
        VR = adsk.core.ValueInput.createByReal
        NEW = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
        JOIN = adsk.fusion.FeatureOperations.JoinFeatureOperation
        CUT = adsk.fusion.FeatureOperations.CutFeatureOperation
        POS = adsk.fusion.ExtentDirections.PositiveExtentDirection
        M = lambda x, y, z: adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)

        target = None
        for occ in root.allOccurrences:
            b = occ.component.bRepBodies.itemByName('Floor_B')
            if b:
                target = (occ.component, b)
        if not target:
            raise RuntimeError('ไม่พบ body Floor_B')
        comp, body = target

        def zplane(c, z):
            pi = c.constructionPlanes.createInput()
            pi.setByOffset(c.xYConstructionPlane, VR(z / 10.0))
            return c.constructionPlanes.add(pi)

        def sketch(c, z, name, rs=(), circles=()):
            sk = c.sketches.add(zplane(c, z))
            sk.name = name
            for (x1, y1, x2, y2) in rs:
                sk.sketchCurves.sketchLines.addTwoPointRectangle(sk.modelToSketchSpace(M(x1, y1, z)), sk.modelToSketchSpace(M(x2, y2, z)))
            for (x, y, d) in circles:
                sk.sketchCurves.sketchCircles.addByCenterRadius(sk.modelToSketchSpace(M(x, y, z)), d / 20.0)
            return sk

        def all_profiles(sk):
            col = adsk.core.ObjectCollection.create()
            for i in range(sk.profiles.count):
                col.add(sk.profiles.item(i))
            return col

        def ext(c, col, h, op, b=None):
            ei = c.features.extrudeFeatures.createInput(col, op)
            ei.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(VR(h / 10.0)), POS)
            if b is not None:
                ei.participantBodies = [b]
            return c.features.extrudeFeatures.add(ei)

        # 1) แท่นรองแบต + ฐานล้อประคอง (ทึบ ในพื้น B) z 5→15
        ext(comp, all_profiles(sketch(comp, FLOOR_T, 'battery bed', rs=[(BED_X0, BED_Y0, BED_X1, BED_Y1)])), BED_TOP - FLOOR_T, JOIN, body)
        # 2) เบ้าหน้าแปลน z 11→15
        px, py = FL_X / 2 + CLR, FL_Y / 2 + CLR
        ext(comp, all_profiles(sketch(comp, SEAT_Z, 'caster flange pocket', rs=[(CX - px, CY - py, CX + px, CY + py)])), BED_TOP - SEAT_Z, CUT, body)
        # 3) รูถ้วยทะลุ z 0→11
        ext(comp, all_profiles(sketch(comp, 0.0, 'caster cup hole', circles=[(CX, CY, CUP_HOLE_D)])), SEAT_Z, CUT, body)
        # 4) รูเม็ดฝังร้อน M4 ลึก 8 ลงจากผิวยึด
        hz = SEAT_Z - INSERT_L
        ext(comp, all_profiles(sketch(comp, hz, 'caster M4 inserts', circles=[(CX - HOLE_PITCH / 2, CY, INSERT_D), (CX + HOLE_PITCH / 2, CY, INSERT_D)])), INSERT_L, CUT, body)
        # 5) เติมผนังช่องแบตจาก z20 → z30
        t = WALL_T
        walls = [(IN_X0 - t, IN_Y0 - t, IN_X1 + t, IN_Y0), (IN_X0 - t, IN_Y0, IN_X0, IN_Y1), (IN_X1, IN_Y0, IN_X1 + t, IN_Y1)]
        ext(comp, all_profiles(sketch(comp, OLD_WALL_TOP, 'battery walls +10', rs=walls)), WALL_ADD, JOIN, body)

        # 6) ยกแบตจำลองขึ้น 10 (z 5→15)
        for o in root.occurrences:
            if o.component.name.startswith('LiPo_3S_2200'):
                try:
                    o.isGrounded = False
                except Exception:
                    pass
                m = o.transform2
                m.translation = adsk.core.Vector3D.create(0, 0, (BED_TOP - FLOOR_T) / 10.0)
                o.transform2 = m
                try:
                    design.snapshots.add()
                except Exception:
                    pass
                try:
                    o.isGrounded = True
                except Exception:
                    pass

        # 7) ล้อประคองจำลอง: หน้าแปลน + ถ้วย + ลูกบอล
        occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        c = occ.component
        c.name = 'Caster_CY-15A (measured)'
        ext(c, all_profiles(sketch(c, SEAT_Z, 'flange', rs=[(CX - FL_X / 2, CY - FL_Y / 2, CX + FL_X / 2, CY + FL_Y / 2)])), FL_T, NEW)
        ext(c, all_profiles(sketch(c, SEAT_Z - CUP_H, 'cup', circles=[(CX, CY, CUP_D)])), CUP_H, NEW)
        tb = adsk.fusion.TemporaryBRepManager.get()
        ball = tb.createSphere(M(CX, CY, SEAT_Z - BALL_CZ), BALL_D / 20.0)
        bf = c.features.baseFeatures.add()
        bf.startEdit()
        c.bRepBodies.add(ball, bf)
        bf.finishEdit()
        try:
            occ.isGrounded = True
        except Exception:
            pass
        bottom = SEAT_Z - BALL_CZ - BALL_D / 2
        if not globals().get('BRIDGE'):
            ui.messageBox('เพิ่มฐานล้อประคอง CY-15A + แท่นแบตแล้ว\nก้นลูกบอล z = {:.2f} mm (ดิน = -{:.0f})'.format(bottom, GROUND_CLR))
    except Exception:
        if ui:
            ui.messageBox('ผิดพลาด:\n{}'.format(traceback.format_exc()))
