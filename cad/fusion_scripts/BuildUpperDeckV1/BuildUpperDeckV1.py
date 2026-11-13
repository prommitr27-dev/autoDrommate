# autoDrommate — ชั้นบน หน้า/ท้าย v1 เพิ่มลงในแบบที่เปิดอยู่ (รัน BuildFloorV1 ก่อน)
# พิกัดเหมือน BuildFloorV1: X ซ้าย→ขวา 0..250, Y = -(ระยะจากหน้า), Z = ความสูงจากใต้พื้นหุ่น
# ตัวเลขจาก 07 (แบ่งชิ้นพิมพ์): หน้า 200 x 120 (y 10-130), ท้าย 200 x 115 (y 130-245), รอยต่อที่ y 130
import traceback
import adsk.core
import adsk.fusion

PARAMS = [
    ('deck_t', '4 mm', 'ความหนาชั้นบน [สมมติ: รับ Pi/buck เบา]'),
    ('deck_z', '45 mm', 'ความสูงใต้ชั้นบนจากใต้พื้น [สมมติ: มอเตอร์สูงสุด ~36.5, MDD3A/แบต ~25 + เผื่อสาย]'),
    ('deck_front_y', '10 mm', 'ขอบหน้าชั้นบน'),
    ('deck_seam_y', '130 mm', 'รอยต่อชั้นบน (buck ≤ 126, Pi ≥ 140)'),
    ('deck_rear_y', '245 mm', 'ขอบท้ายชั้นบน'),
    ('deck_lap', '20 mm', 'ระยะซ้อนทับ'),
    ('deck_wheel_notch_x', '37 mm', 'บากหลบล้อถึง x นี้ (ผิวในล้อ 33 + แหวน 1 + เผื่อ 3) [ล้อจริง ⌀68 กว้าง 31.75 จาก Fusion]'),
    ('deck_wheel_notch_r', '37 mm', 'ครึ่งความยาวบากหลบล้อ (รัศมี 34 + เผื่อ 3)'),
]
X0, W = 25.0, 200.0
BOLT_X = [50, 95, 155, 200]
DOWEL_X = [72, 178]


def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        design = adsk.fusion.Design.cast(app.activeProduct)
        if design is None:
            app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
            design = adsk.fusion.Design.cast(app.activeProduct)
        root = design.rootComponent
        up = design.userParameters
        for n, v, c in PARAMS:
            if up.itemByName(n) is None:
                up.add(n, adsk.core.ValueInput.createByString(v), 'mm', c)
        if up.itemByName('bolt_d') is None:
            up.add('bolt_d', adsk.core.ValueInput.createByString('3.2 mm'), 'mm', 'รูน็อต M3 (Joo ใช้ประจำ 3.1-3.2)')
        if up.itemByName('dowel_d') is None:
            up.add('dowel_d', adsk.core.ValueInput.createByString('3.1 mm'), 'mm', 'รูหมุด 3 mm [สมมติ]')

        def mm(name):
            return up.itemByName(name).value * 10.0

        P = lambda x, y: adsk.core.Point3D.create(x / 10.0, -y / 10.0, 0)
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

        def rect_sketch(comp, z_expr, rects, name):
            sk = comp.sketches.add(plane(comp, z_expr))
            sk.name = name
            for (x1, y1, x2, y2) in rects:
                sk.sketchCurves.sketchLines.addTwoPointRectangle(P(x1, y1), P(x2, y2))
            return sk

        def extrude(comp, sk, depth_expr, op, direction=POS, body=None):
            col = adsk.core.ObjectCollection.create()
            for i in range(sk.profiles.count):
                col.add(sk.profiles.item(i))
            ei = comp.features.extrudeFeatures.createInput(col, op)
            ei.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(VS(depth_expr)), direction)
            if body is not None:
                ei.participantBodies = [body]
            return comp.features.extrudeFeatures.add(ei)

        def holes(comp, body, z_top_expr, pts, d_expr, name):
            sk = comp.sketches.add(plane(comp, z_top_expr))
            sk.name = name
            for (x, y) in pts:
                sk.sketchCurves.sketchCircles.addByCenterRadius(P(x, y), mm(d_expr) / 20.0)
            extrude(comp, sk, 'deck_t', CUT, NEG, body)

        x1 = X0 + W
        fy, seam, ry, lap = mm('deck_front_y'), mm('deck_seam_y'), mm('deck_rear_y'), mm('deck_lap')
        a, b = seam - lap / 2, seam + lap / 2
        bolt_pts = [(x, a + 4) for x in BOLT_X] + [(x, b - 4) for x in BOLT_X]
        dowel_pts = [(x, seam) for x in DOWEL_X]

        def wheel_notch(comp, body, z_expr, name):
            nx, nr, ay = mm('deck_wheel_notch_x'), mm('deck_wheel_notch_r'), 110.0
            sk = rect_sketch(comp, z_expr, [(X0 - 1, ay - nr, nx, ay + nr), (250 - nx, ay - nr, x1 + 1, ay + nr)], name)
            extrude(comp, sk, 'deck_t', CUT, POS, body)

        occF = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        F = occF.component
        F.name = 'Deck_Front (200x120) v1'
        bodyF = extrude(F, rect_sketch(F, 'deck_z', [(X0, fy, x1, a)], 'front main'), 'deck_t', NEW).bodies.item(0)
        bodyF.name = 'Deck_Front'
        extrude(F, rect_sketch(F, 'deck_z', [(X0, a, x1, b)], 'front lap (ซีกล่าง)'), 'deck_t/2', JOIN, POS, bodyF)
        wheel_notch(F, bodyF, 'deck_z', 'front wheel notches')
        holes(F, bodyF, 'deck_z + deck_t/2', bolt_pts, 'bolt_d', 'front bolt holes')
        holes(F, bodyF, 'deck_z + deck_t/2', dowel_pts, 'dowel_d', 'front dowel holes')

        occR = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        R = occR.component
        R.name = 'Deck_Rear (200x115) v1'
        bodyR = extrude(R, rect_sketch(R, 'deck_z', [(X0, b, x1, ry)], 'rear main'), 'deck_t', NEW).bodies.item(0)
        bodyR.name = 'Deck_Rear'
        extrude(R, rect_sketch(R, 'deck_z + deck_t/2', [(X0, a, x1, b)], 'rear lap (ซีกบน)'), 'deck_t/2', JOIN, POS, bodyR)
        wheel_notch(R, bodyR, 'deck_z', 'rear wheel notches')
        holes(R, bodyR, 'deck_z + deck_t', bolt_pts, 'bolt_d', 'rear bolt holes')
        holes(R, bodyR, 'deck_z + deck_t', dowel_pts, 'dowel_d', 'rear dowel holes')

        app.activeViewport.fit()
        ui.messageBox('เพิ่มชั้นบน หน้า/ท้าย v1 แล้ว\n'
                      'deck_z (ความสูง) ยังเป็น [สมมติ] 45 mm\n'
                      'ยังไม่มีเสา/รูยึดอุปกรณ์ — รอบถัดไป')
    except Exception:
        if ui:
            ui.messageBox('ผิดพลาด:\n{}'.format(traceback.format_exc()))
