# autoDrommate — สร้างแผ่นพื้น A/B v1 ใน Fusion 360 (ไฟล์ใหม่ ยังไม่บันทึก)
# ตัวเลขมาจาก engineering_project/06 (layout v3) และ 07 (แบ่งชิ้นพิมพ์ + รอยต่อ)
# ระบบพิกัด: X = ซ้าย→ขวา 0..250 mm, Y = -(ระยะจากหน้าหุ่น) → หน้าหุ่นอยู่ด้านบนในมุมมอง Top
# ค่าทั้งหมดบันทึกไว้ใน Modify > Change Parameters: ความหนา/ความลึกอัปเดตตามทันที
# ส่วนขนาดในสเก็ตช์ (ตำแหน่งรู บ่า ร่องล้อ) ให้แก้ใน PARAMS ด้านล่างแล้วรันสคริปต์ใหม่
# รอยต่อ: แต่ละซีก lap หนาแค่ plate_t/2 = 2.5 mm บางเกินเม็ดฝังร้อน → ใช้น็อต M3 ทะลุ + แหวน + น็อตตัวเมียล็อก (nyloc)

import traceback
import adsk.core
import adsk.fusion

PARAMS = [  # ชื่อ, ค่า, คำอธิบาย
    ('plate_t', '5 mm', 'ความหนาแผ่นพื้น (lap แต่ละซีก = ครึ่ง) [07]'),
    ('plate_x0', '25 mm', 'ขอบซ้ายแผ่น (กว้าง 200 = เต็มกรอบพิมพ์)'),
    ('plate_w', '200 mm', 'ความกว้างแผ่น'),
    ('seam_y', '190 mm', 'แนวรอยต่อ A/B จากหน้า (ระหว่าง MDD3A กับแบต)'),
    ('lap_len', '20 mm', 'ระยะซ้อนทับ'),
    ('floor_len', '250 mm', 'ความยาวรวมหน้า-ท้าย'),
    ('bolt_d', '3.2 mm', 'รูน็อต M3 (Joo ใช้ประจำ 3.1-3.2 [จริง])'),
    ('dowel_d', '3.1 mm', 'รูหมุดจัดแนว 3 mm [สมมติ: ปรับตามชิ้นทดสอบ]'),
    ('axle_y', '110 mm', 'เพลาล้อจากหน้า [06]'),
    ('wheel_d', '65 mm', 'ล้อ'),
    ('wheel_clr', '3 mm', 'ระยะห่างรอบล้อ'),
    ('wheel_in', '27 mm', 'ด้านในของล้อซ้ายจากขอบหุ่น [layout v3]'),
    ('brk_w', '32.5 mm', 'ฐาน bracket ลึก 32.5 ตามแกนเพลา (X) รวมแผ่นตั้งหนา 3.1; แผ่นตั้งฝั่งล้อ ฐานยื่นเข้าหาตัวหุ่น [จริง: drawing Joo 2026-11-13]'),
    ('brk_l', '26.3 mm', 'ฐาน bracket กว้าง 26.3 (แกน Y) [จริง: drawing]'),
    ('brk_axis_h', '21 mm', 'ใต้ฐาน bracket ถึงกลางแกนมอเตอร์ [จริง: drawing] → ใต้ฐานสูงจากดิน 32.5-21 = 11.5'),
    ('brk_hole_pitch_y', '16 mm', 'รูฐาน 4 รู Ø3.5 ระยะตามแกน Y [จริง]'),
    ('brk_hole_pitch_x', '14 mm', 'รูฐาน 4 รู ระยะตามแกน X [จริง]'),
    ('brk_hole_x0', '7.7 mm', 'ผิวหลังแผ่นตั้งถึงแถวรูแรก [จริง: Joo วัดประมาณ 7.7]'),
    ('brk_x_in', '33 mm', 'ขอบ bracket ซ้ายจากขอบหุ่น (เหลือผนังบ่า ~3 mm จากร่องล้อ) [สมมติ: ต้องวัด]'),
    ('brk_clr', '0.1 mm', 'ค่าเผื่อบ่า bracket ต่อด้าน (หลวม 0.2 → ล้อเอียง ≤ 0.67°) [07 ข้อ 4]'),
    ('pocket_d', '2 mm', 'ความลึกบ่า bracket'),
    ('csk_d', '6.3 mm', 'ปากรูหัวจม M3 (หัว ~6 mm) [สเปกทั่วไป ISO 10642]'),
    ('csk_depth', '1.5 mm', 'ลึกหัวจม 90° (6.3→3.3 mm) < ซีก lap 2.5 ✓'),
]
BOLT_X = [50, 95, 155, 200]   # mm จากขอบซ้าย (07)
DOWEL_X = [72, 178]


def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        design = adsk.fusion.Design.cast(app.activeProduct)
        design.designType = adsk.fusion.DesignTypes.ParametricDesignType
        root = design.rootComponent
        up = design.userParameters
        for n, v, c in PARAMS:
            up.add(n, adsk.core.ValueInput.createByString(v), 'mm', c)

        def mm(name):
            return up.itemByName(name).value * 10.0  # cm → mm

        P = lambda x, y, z=0: adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)
        VS = adsk.core.ValueInput.createByString
        NEW = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
        JOIN = adsk.fusion.FeatureOperations.JoinFeatureOperation
        CUT = adsk.fusion.FeatureOperations.CutFeatureOperation
        POS = adsk.fusion.ExtentDirections.PositiveExtentDirection
        NEG = adsk.fusion.ExtentDirections.NegativeExtentDirection

        def plane(comp, z_expr):
            pi = comp.constructionPlanes.createInput()
            pi.setByOffset(comp.xYConstructionPlane, VS(z_expr))
            return comp.constructionPlanes.add(pi)

        def rect(sk, x1, y1, x2, y2):
            sk.sketchCurves.sketchLines.addTwoPointRectangle(P(x1, y1), P(x2, y2))

        def extrude(comp, sk, depth_expr, op, direction=POS, body=None):
            col = adsk.core.ObjectCollection.create()
            for i in range(sk.profiles.count):
                col.add(sk.profiles.item(i))
            ei = comp.features.extrudeFeatures.createInput(col, op)
            ei.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(VS(depth_expr)), direction)
            if body is not None:
                ei.participantBodies = [body]
            return comp.features.extrudeFeatures.add(ei)

        def holes(comp, body, z_top_expr, pts, d_expr):
            sk = comp.sketches.add(plane(comp, z_top_expr))
            for (x, y) in pts:
                sk.sketchCurves.sketchCircles.addByCenterRadius(P(x, y), mm(d_expr) / 20.0)
            extrude(comp, sk, 'plate_t', CUT, NEG, body)
            return sk

        def countersinks(comp, body, pts):
            # รูหัวจม M3 90° จากใต้พื้น: วงกลม Ø csk_d ที่ z=0 ตัดขึ้นด้วยมุมเรียว -45° → กรวย
            sk = comp.sketches.add(comp.xYConstructionPlane)
            for (x, y) in pts:
                sk.sketchCurves.sketchCircles.addByCenterRadius(P(x, y), mm('csk_d') / 20.0)
            col = adsk.core.ObjectCollection.create()
            for i in range(sk.profiles.count):
                col.add(sk.profiles.item(i))
            ei = comp.features.extrudeFeatures.createInput(col, CUT)
            ei.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(VS('csk_depth')), POS, VS('-45 deg'))
            ei.participantBodies = [body]
            f = comp.features.extrudeFeatures.add(ei)
            sk.name = 'countersinks (ใต้พื้น)'
            return f

        x0, w, t = mm('plate_x0'), mm('plate_w'), mm('plate_t')
        x1 = x0 + w
        seam, lap, L = mm('seam_y'), mm('lap_len'), mm('floor_len')
        a, b = seam - lap / 2, seam + lap / 2
        bolt_pts = [(x, a + 4) for x in BOLT_X] + [(x, b - 4) for x in BOLT_X]
        dowel_pts = [(x, seam) for x in DOWEL_X]

        # ---------- พื้น A ----------
        occA = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        A = occA.component
        A.name = 'Floor_A (200x190) v1'
        sk = A.sketches.add(A.xYConstructionPlane); sk.name = 'A main'
        rect(sk, x0, 0, x1, a)
        bodyA = extrude(A, sk, 'plate_t', NEW).bodies.item(0)
        bodyA.name = 'Floor_A'
        sk = A.sketches.add(A.xYConstructionPlane); sk.name = 'A lap (ซีกล่าง)'
        rect(sk, x0, a, x1, b)
        extrude(A, sk, 'plate_t/2', JOIN, POS, bodyA)
        # ร่องหลบล้อ (ล้อตัดผ่านระนาบพื้น)
        r = mm('wheel_d') / 2 + mm('wheel_clr')
        ay, win = mm('axle_y'), mm('wheel_in')
        sk = A.sketches.add(A.xYConstructionPlane); sk.name = 'wheel notches'
        rect(sk, x0, ay - r, win + mm('wheel_clr'), ay + r)
        rect(sk, 250 - win - mm('wheel_clr'), ay - r, x1, ay + r)
        extrude(A, sk, 'plate_t', CUT, POS, bodyA)
        # บ่า bracket มอเตอร์ (กันหมุน → ล้อตรง R-P06)
        bw, bl, c = mm('brk_w'), mm('brk_l'), mm('brk_clr')
        bx = mm('brk_x_in')
        sk = A.sketches.add(plane(A, 'plate_t')); sk.name = 'motor bracket pockets'
        rect(sk, bx - c, ay - bl / 2 - c, bx + bw + c, ay + bl / 2 + c)
        rect(sk, 250 - bx - bw - c, ay - bl / 2 - c, 250 - bx + c, ay + bl / 2 + c)
        extrude(A, sk, 'pocket_d', CUT, NEG, bodyA)
        # รูน็อตยึด bracket 4 รู/ข้าง (ใส่น็อตหัวจมจากใต้พื้น)
        px, py, x0h = mm('brk_hole_pitch_x'), mm('brk_hole_pitch_y'), mm('brk_hole_x0')
        bp = []
        for xr in (bx + x0h, bx + x0h + px):
            for yr in (ay - py / 2, ay + py / 2):
                bp.append((xr, yr))
                bp.append((250 - xr, yr))
        holes(A, bodyA, 'plate_t', bp, 'bolt_d').name = 'motor bracket bolt holes'
        countersinks(A, bodyA, bp)
        holes(A, bodyA, 'plate_t/2', bolt_pts, 'bolt_d').name = 'A bolt holes'
        holes(A, bodyA, 'plate_t/2', dowel_pts, 'dowel_d').name = 'A dowel holes'
        countersinks(A, bodyA, bolt_pts)

        # ---------- พื้น B ----------
        occB = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        B = occB.component
        B.name = 'Floor_B (200x60) v1'
        sk = B.sketches.add(B.xYConstructionPlane); sk.name = 'B main'
        rect(sk, x0, b, x1, L)
        bodyB = extrude(B, sk, 'plate_t', NEW).bodies.item(0)
        bodyB.name = 'Floor_B'
        sk = B.sketches.add(plane(B, 'plate_t/2')); sk.name = 'B lap (ซีกบน)'
        rect(sk, x0, a, x1, b)
        extrude(B, sk, 'plate_t/2', JOIN, POS, bodyB)
        holes(B, bodyB, 'plate_t', bolt_pts, 'bolt_d').name = 'B bolt holes'
        holes(B, bodyB, 'plate_t', dowel_pts, 'dowel_d').name = 'B dowel holes'

        app.activeViewport.fit()
        ui.messageBox('สร้างพื้น A/B v1 แล้ว\n'
                      'ความหนา/ความลึกแก้ได้ใน Modify > Change Parameters\n'
                      'ขนาดอื่นแก้ใน PARAMS ในสคริปต์แล้วรันใหม่\n'
                      'ค่า bracket (brk_*) ยังเป็น [สมมติ] ต้องวัดของจริง\n'
                      'บันทึกไฟล์เป็น "autoDrommate chassis v1"')
    except Exception:
        if ui:
            ui.messageBox('ผิดพลาด:\n{}'.format(traceback.format_exc()))
