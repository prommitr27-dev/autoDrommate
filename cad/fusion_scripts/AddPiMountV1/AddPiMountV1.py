# autoDrommate — รูยึด Raspberry Pi 5 บน Deck_Rear + บอร์ดจำลอง
# Pi 5: บอร์ด 85 x 56, รู M2.5 4 รู ระยะ 58 x 49 ห่างขอบ 3.5 [สเปก Raspberry Pi mechanical drawing]
# รู Ø2.7 = M2.5 + 0.2 (แนวเดียวกับ M3 = 3.2 ของ Joo), ยึดด้วยเสาทองเหลือง M2.5 สูง 6 [สมมติ] + น็อตตัวเมียใต้ชั้นบน
# ตำแหน่ง (มุมซ้ายหน้าบอร์ด) x 25, ห่างหน้า 150 (layout v3 เดิม x 20 y 140 ชนยาง: ยางสูงถึง z 58 อยู่ x ≤ 33, y 76–144
#   ส่วนบอร์ดอยู่ z 55) → ขยับให้พ้นยาง 6 mm, รูพ้นบากหลบล้อ (ถึง y 147), ห่างเสา (45,150) 16.9 mm, ห่างเสา LiDAR (x 112) 2 mm [เสา LiDAR ตัดออกแล้ว 2026-11-19]
import traceback
import adsk.core
import adsk.fusion

PI_X0, PI_Y0 = 25.0, 150.0
BOARD = (85.0, 56.0, 1.6)
HOLES = [(3.5, 3.5), (61.5, 3.5), (3.5, 52.5), (61.5, 52.5)]
HOLE_D = 2.7
DECK_Z, DECK_T = 45.0, 4.0
STANDOFF_H = 6.0


def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        design = adsk.fusion.Design.cast(app.activeProduct)
        root = design.rootComponent
        VR = adsk.core.ValueInput.createByReal
        NEW = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
        CUT = adsk.fusion.FeatureOperations.CutFeatureOperation
        POS = adsk.fusion.ExtentDirections.PositiveExtentDirection
        M = lambda x, y, z: adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)
        comp = body = None
        for occ in root.allOccurrences:
            b = occ.component.bRepBodies.itemByName('Deck_Rear')
            if b:
                comp, body = occ.component, b
        if comp is None:
            raise RuntimeError('ไม่พบ Deck_Rear')

        def zplane(c, z):
            pi = c.constructionPlanes.createInput()
            pi.setByOffset(c.xYConstructionPlane, VR(z / 10.0))
            return c.constructionPlanes.add(pi)

        def extrude(c, sk, h, op, b=None):
            col = adsk.core.ObjectCollection.create()
            for i in range(sk.profiles.count):
                col.add(sk.profiles.item(i))
            ei = c.features.extrudeFeatures.createInput(col, op)
            ei.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(VR(h / 10.0)), POS)
            if b is not None:
                ei.participantBodies = [b]
            return c.features.extrudeFeatures.add(ei)

        pts = [(PI_X0 + dx, PI_Y0 + dy) for (dx, dy) in HOLES]
        sk = comp.sketches.add(zplane(comp, DECK_Z))
        sk.name = 'Pi5 M2.5 holes'
        for (x, y) in pts:
            sk.sketchCurves.sketchCircles.addByCenterRadius(sk.modelToSketchSpace(M(x, y, DECK_Z)), HOLE_D / 20.0)
        extrude(comp, sk, DECK_T, CUT, body)

        occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        c = occ.component
        c.name = 'RPi5 board (dummy 85x56)'
        zb = DECK_Z + DECK_T + STANDOFF_H
        sk = c.sketches.add(zplane(c, zb))
        sk.name = 'board'
        sk.sketchCurves.sketchLines.addTwoPointRectangle(sk.modelToSketchSpace(M(PI_X0, PI_Y0, zb)), sk.modelToSketchSpace(M(PI_X0 + BOARD[0], PI_Y0 + BOARD[1], zb)))
        extrude(c, sk, BOARD[2], NEW)
        sk = c.sketches.add(zplane(c, DECK_Z + DECK_T))
        sk.name = 'M2.5 standoffs'
        for (x, y) in pts:
            sk.sketchCurves.sketchCircles.addByCenterRadius(sk.modelToSketchSpace(M(x, y, DECK_Z + DECK_T)), 0.25)
        extrude(c, sk, STANDOFF_H, NEW)
        try:
            occ.isGrounded = True
        except Exception:
            pass
        if not globals().get('BRIDGE'):
            ui.messageBox('เจาะรู Pi 5 ใน Deck_Rear + บอร์ดจำลองแล้ว\nรู: ' + ', '.join('(%.1f,%.1f)' % p for p in pts))
    except Exception:
        if ui:
            ui.messageBox('ผิดพลาด:\n{}'.format(traceback.format_exc()))
