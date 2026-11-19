# autoDrommate — ที่ยึด IMU BNO085 (08 §1)
# บอร์ด Adafruit 4754: 25.4 x 22.9, รู 4 มุมห่าง 20.32 x 17.78 [สเปก fab print]; Ø รู ไม่ระบุ → Ø2.7 (M2.5) [สมมติ]
# ตำแหน่ง: กึ่งกลางหุ่นบนแนวเพลาล้อ (125,112) — ไกลมอเตอร์ (x < 60 / > 190) และ MDD3A (y ≥ 136), ใต้ชั้นบน (z 45)
#   ใกล้แนวเพลา → ตอนหมุนอยู่กับที่ ความเร่งสู่ศูนย์กลางที่ IMU ≈ 0 ; แกน x บอร์ด = แกน x หุ่น
# ยึด: เสาพิมพ์ 4 ต้น Ø6 สูง 5 (บอร์ดลอยจากพื้น ไม่โดนขาบัดกรีใต้บอร์ด) รูทะลุ Ø2.7
#   M2.5x14 หัวจมจากใต้พื้น (หัวจม Ø5.2 ลึก 1.25) + น็อตตัวเมียบนบอร์ด: 5 + 5 + 1.6 + 2 = 13.6 ≤ 14 ✓ [สมมติ ความหนาบอร์ด 1.6, น็อต M2.5 สูง 2]
import traceback
import adsk.core
import adsk.fusion

CX, CY = 125.0, 112.0
BW, BH = 25.4, 22.9
HX, HY = 20.32, 17.78
FLOOR_T, BOSS_H, BOSS_D = 5.0, 5.0, 6.0
HOLE_D, CSK_D, CSK_DEPTH = 2.7, 5.2, 1.25


def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        design = adsk.fusion.Design.cast(app.activeProduct)
        root = design.rootComponent
        M = lambda x, y, z: adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)
        VR = adsk.core.ValueInput.createByReal
        FO = adsk.fusion.FeatureOperations
        POS = adsk.fusion.ExtentDirections.PositiveExtentDirection
        tb = adsk.fusion.TemporaryBRepManager.get()
        holes = [(CX + sx * HX / 2, CY + sy * HY / 2) for sx in (-1, 1) for sy in (-1, 1)]

        fcomp = fbody = None
        for occ in root.allOccurrences:
            b = occ.component.bRepBodies.itemByName('Floor_A')
            if b:
                fcomp, fbody = occ.component, b
        if fcomp is None:
            raise RuntimeError('ไม่พบ Floor_A')
        if fcomp.sketches.itemByName('IMU bosses') is not None:
            raise RuntimeError('มีที่ยึด IMU อยู่แล้ว (รันซ้ำ) — ไม่ทำอะไร')

        def zplane(z):
            if z == 0:
                return fcomp.xYConstructionPlane
            pi = fcomp.constructionPlanes.createInput()
            pi.setByOffset(fcomp.xYConstructionPlane, VR(z / 10.0))
            return fcomp.constructionPlanes.add(pi)

        def ext(name, op, z, h, d, taper=None):
            sk = fcomp.sketches.add(zplane(z))
            sk.name = name
            for (x, y) in holes:
                sk.sketchCurves.sketchCircles.addByCenterRadius(sk.modelToSketchSpace(M(x, y, z)), d / 20.0)
            col = adsk.core.ObjectCollection.create()
            for i in range(sk.profiles.count):
                col.add(sk.profiles.item(i))
            ei = fcomp.features.extrudeFeatures.createInput(col, op)
            dd = adsk.fusion.DistanceExtentDefinition.create(VR(h / 10.0))
            if taper is None:
                ei.setOneSideExtent(dd, POS)
            else:
                ei.setOneSideExtent(dd, POS, VR(taper))
            ei.participantBodies = [fbody]
            fcomp.features.extrudeFeatures.add(ei)

        ext('IMU bosses', FO.JoinFeatureOperation, FLOOR_T, BOSS_H, BOSS_D)
        ext('IMU holes', FO.CutFeatureOperation, 0.0, FLOOR_T + BOSS_H, HOLE_D)
        ext('IMU countersinks', FO.CutFeatureOperation, 0.0, CSK_DEPTH, CSK_D, -0.785398)

        z0 = FLOOR_T + BOSS_H
        obb = adsk.core.OrientedBoundingBox3D.create(M(CX, CY, z0 + 0.8), adsk.core.Vector3D.create(1, 0, 0), adsk.core.Vector3D.create(0, 1, 0),
                                                    BW / 10.0, BH / 10.0, 0.16)
        board = tb.createBox(obb)
        for (x, y) in holes:
            tb.booleanOperation(board, tb.createCylinderOrCone(M(x, y, z0 - 1), HOLE_D / 20.0, M(x, y, z0 + 3), HOLE_D / 20.0),
                                adsk.fusion.BooleanTypes.DifferenceBooleanType)
        occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        c = occ.component
        c.name = 'IMU BNO085 board (dummy)'
        bf = c.features.baseFeatures.add()
        bf.startEdit()
        try:
            c.bRepBodies.add(board, bf).name = 'BNO085 25.4x22.9'
        finally:
            bf.finishEdit()
        try:
            occ.isGrounded = True
        except Exception:
            pass
        try:
            design.activateRootComponent()
        except Exception:
            pass
        if not globals().get('BRIDGE'):
            ui.messageBox('เพิ่มที่ยึด IMU แล้ว: ศูนย์ (%.0f,%.0f), เสา Ø%.0f สูง %.0f, บอร์ด z %.1f–%.1f' % (CX, CY, BOSS_D, BOSS_H, z0, z0 + 1.6))
    except Exception:
        if ui:
            ui.messageBox('ผิดพลาด:\n{}'.format(traceback.format_exc()))
