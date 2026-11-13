# autoDrommate — รูยึด Cytron MDD3A บน Floor_A + บอร์ดจำลอง
# MDD3A: บอร์ด 48.26 x 41.66, รู Ø3 x4 ห่าง 43.18 x 36.58 (ห่างขอบ 2.54) [datasheet Cytron MDD3A Rev1.0 Fig.2]
#   สูงรวม 13.6 [สเปก ร้าน Sharvi]
# ยึด: น็อตหัวจม M2.5 จากใต้พื้น (ใต้พื้นเรียบ) → เสาทองเหลือง M2.5 สูง 6 [สมมติ] เป็นตัวเมีย → บอร์ด → น็อต M2.5
#   (รูบอร์ด Ø3 ใส่ M2.5 ได้แน่นอน; M3 = 3.0 พอดีรูเกินไป)
# รูพื้น Ø2.7 (M2.5 + 0.2 ตามแนว Joo), หัวจม 90° Ø5.2 (หัว ISO 10642 M2.5 dk ≤ 5.0) ลึก 1.25
# ตำแหน่ง: ศูนย์บอร์ด (125, 157) เท่า layout v3 เดิม, ด้านยาวตาม X → x 100.9–149.1, y 136.2–177.8
#   ห่างมอเตอร์ (y ≤ 122.5) 13.7, ห่างผนังช่องแบต (y 186) 8.2, ไม่ทับรูรอยต่อ (y 184) / หมุด (x 72, 178)
import traceback
import adsk.core
import adsk.fusion

CX, CY = 125.0, 157.0
BW, BL, BH = 48.26, 41.66, 13.6
PX, PY = 43.18, 36.58
HOLE_D, CSK_D = 2.7, 5.2
CSK_DEPTH = (CSK_D - HOLE_D) / 2
FLOOR_T, STANDOFF_H = 5.0, 6.0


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
            b = occ.component.bRepBodies.itemByName('Floor_A')
            if b:
                comp, body = occ.component, b
        if comp is None:
            raise RuntimeError('ไม่พบ Floor_A')

        def zplane(c, z):
            pi = c.constructionPlanes.createInput()
            pi.setByOffset(c.xYConstructionPlane, VR(z / 10.0))
            return c.constructionPlanes.add(pi)

        def extrude(c, sk, h, op, b=None, taper=None):
            col = adsk.core.ObjectCollection.create()
            for i in range(sk.profiles.count):
                col.add(sk.profiles.item(i))
            ei = c.features.extrudeFeatures.createInput(col, op)
            d = adsk.fusion.DistanceExtentDefinition.create(VR(h / 10.0))
            if taper is None:
                ei.setOneSideExtent(d, POS)
            else:
                ei.setOneSideExtent(d, POS, VR(taper))
            if b is not None:
                ei.participantBodies = [b]
            return c.features.extrudeFeatures.add(ei)

        def circles(c, z, pts, dia, name):
            sk = c.sketches.add(c.xYConstructionPlane if z == 0 else zplane(c, z))
            sk.name = name
            for (x, y) in pts:
                sk.sketchCurves.sketchCircles.addByCenterRadius(sk.modelToSketchSpace(M(x, y, z)), dia / 20.0)
            return sk

        pts = [(CX + sx * PX / 2, CY + sy * PY / 2) for sx in (-1, 1) for sy in (-1, 1)]
        extrude(comp, circles(comp, 0.0, pts, HOLE_D, 'MDD3A M2.5 holes'), FLOOR_T, CUT, body)
        extrude(comp, circles(comp, 0.0, pts, CSK_D, 'MDD3A M2.5 countersinks'), CSK_DEPTH, CUT, body, -0.785398)

        occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        c = occ.component
        c.name = 'MDD3A (dummy 48.26x41.66x13.6)'
        z0 = FLOOR_T + STANDOFF_H
        sk = c.sketches.add(zplane(c, z0))
        sk.name = 'board envelope'
        sk.sketchCurves.sketchLines.addTwoPointRectangle(sk.modelToSketchSpace(M(CX - BW / 2, CY - BL / 2, z0)), sk.modelToSketchSpace(M(CX + BW / 2, CY + BL / 2, z0)))
        extrude(c, sk, BH, NEW)
        extrude(c, circles(c, FLOOR_T, pts, 5.0, 'M2.5 standoffs'), STANDOFF_H, NEW)
        try:
            occ.isGrounded = True
        except Exception:
            pass
        if not globals().get('BRIDGE'):
            ui.messageBox('เจาะรู MDD3A ใน Floor_A + บอร์ดจำลองแล้ว\nรู: ' + ', '.join('(%.2f,%.2f)' % p for p in pts))
    except Exception:
        if ui:
            ui.messageBox('ผิดพลาด:\n{}'.format(traceback.format_exc()))
