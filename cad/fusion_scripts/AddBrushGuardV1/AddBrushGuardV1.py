# autoDrommate — ฝาครอบบนแปรง (07 §22): กันเศษที่แปรงดีดขึ้นไม่ให้กระเด็นเข้าชั้นอุปกรณ์ แบบเดียวกับ FILAMENT GUARD ของหุ่นเก่า
# เปลือกโค้งร่วมศูนย์แปรง r 22–24 (ห่างขนแปรง 2), x 50–200 (กว้างเท่าแปรง; ตัวรับหัวจบ x 48, หัวแปลง r 2.5 อยู่ในแกน ไม่ชน)
# ช่วงมุม: จากหน้าแปรงที่ผิวพื้น (z 5.5) อ้อมด้านบน ถึงหลังที่ φ 110° (y 50.7, z 17.5) → อยู่สูงกว่ายอดลิ้นตัก (z ≤ 13) จึงสอดถาดจากล่างได้
# ยึด: ขาหน้า y 3.2–8.5 หนา 3 วางบนคานหน้าพื้น A (หลังซี่หน้า y 0–3) + หู 2 ข้าง x 40–50 / 200–210, y 3.2–10.5
#   M3x12 หัวจมจากใต้พื้น + น็อตตัวเมียบนหู ที่ (43.5,6.3) (206.5,6.3): นอกช่องพื้น (x 47–203 เริ่ม y 8.5), มุมน็อต y 3.12 > ซี่ y 3, หัวจม Ø6.3 ไม่ทะลุช่อง
#   (ไม่วางน็อตกลางขา เพราะหัวน็อต/น็อตตัวเมียชนซี่หน้าหรือผิวในของฝาครอบ)
# ทิศพิมพ์: ตะแคง (แกน x ตั้ง) หน้าตัดคงที่ ยาว 150 ≤ 200, ไม่มีส่วนยื่น
import math
import traceback
import adsk.core
import adsk.fusion

AX_Y, AX_Z = 30.0, 10.0
R_IN, R_OUT = 22.0, 24.0
GX0, GX1 = 50.0, 200.0
FLOOR_T = 5.0
FOOT_Y0, FOOT_Y1, FOOT_T = 3.2, 8.5, 3.0
EARS = [(40.0, 50.0), (200.0, 210.0)]
EAR_Y1 = 10.5
REAR_PHI = 110.0
BOLTS = [(43.5, 6.3), (206.5, 6.3)]
BOLT_D, CSK_D, CSK_DEPTH = 3.2, 6.3, 1.5


def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        design = adsk.fusion.Design.cast(app.activeProduct)
        root = design.rootComponent
        M = lambda x, y, z: adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)
        tb = adsk.fusion.TemporaryBRepManager.get()
        UNI = adsk.fusion.BooleanTypes.UnionBooleanType
        DIF = adsk.fusion.BooleanTypes.DifferenceBooleanType
        INT = adsk.fusion.BooleanTypes.IntersectionBooleanType
        VR = adsk.core.ValueInput.createByReal

        def box(x0, y0, z0, x1, y1, z1):
            obb = adsk.core.OrientedBoundingBox3D.create(
                M((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), adsk.core.Vector3D.create(1, 0, 0), adsk.core.Vector3D.create(0, 1, 0),
                abs(x1 - x0) / 10.0, abs(y1 - y0) / 10.0, abs(z1 - z0) / 10.0)
            return tb.createBox(obb)

        def xcyl(x0, x1, d):
            return tb.createCylinderOrCone(M(x0, AX_Y, AX_Z), d / 20.0, M(x1, AX_Y, AX_Z), d / 20.0)

        def zcyl(x, y, z0, z1, d):
            return tb.createCylinderOrCone(M(x, y, z0), d / 20.0, M(x, y, z1), d / 20.0)

        for occ in [o for o in root.occurrences]:
            if occ.component.name.startswith('Brush_Guard'):
                occ.deleteMe()

        # ขอบหลัง: ตัดด้วยระนาบผ่านแกนที่มุม φ = 110° (วัดจากล่าง ไปทางหลัง) → เก็บส่วนที่อยู่ "หน้า" ระนาบนั้น
        # จุดบนระนาบ: (y,z) = (30 + t·sin110, 10 − t·cos110) ; ส่วนหลังระนาบ = ถาดฝั่ง φ < 110 ใต้/หลัง → ตัดออกด้วยกล่องหมุน
        g = xcyl(GX0, GX1, R_OUT * 2)
        tb.booleanOperation(g, xcyl(GX0 - 1, GX1 + 1, R_IN * 2), DIF)
        tb.booleanOperation(g, box(GX0 - 1, 0.0, FLOOR_T + 0.5, GX1 + 1, 60.0, 40.0), INT)        # เหนือผิวพื้น
        a = math.radians(REAR_PHI)
        L = 40.0
        cut = box(GX0 - 2, AX_Y, AX_Z - L, GX1 + 2, AX_Y + L, AX_Z)                                # กล่องมุมหลัง-ล่าง ก่อนหมุน
        rot = adsk.core.Matrix3D.create()
        rot.setToRotation(-(a - math.pi / 2), adsk.core.Vector3D.create(1, 0, 0), M(0, AX_Y, AX_Z))
        tb.transform(cut, rot)
        tb.booleanOperation(g, cut, DIF)
        tb.booleanOperation(g, box(GX0, FOOT_Y0, FLOOR_T, GX1, FOOT_Y1, FLOOR_T + FOOT_T), UNI)    # ขาหน้า
        for (x0, x1) in EARS:
            tb.booleanOperation(g, box(x0, FOOT_Y0, FLOOR_T, x1, EAR_Y1, FLOOR_T + FOOT_T), UNI)
        for (x, y) in BOLTS:
            tb.booleanOperation(g, zcyl(x, y, FLOOR_T - 1, FLOOR_T + FOOT_T + 1, BOLT_D), DIF)
        occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        c = occ.component
        c.name = 'Brush_Guard v1'
        bf = c.features.baseFeatures.add()
        bf.startEdit()
        try:
            c.bRepBodies.add(g, bf).name = 'Brush_Guard'
        finally:
            bf.finishEdit()
        try:
            occ.isGrounded = True
        except Exception:
            pass

        # พื้น A: รูน็อต + หัวจมจากใต้พื้น (ข้ามถ้ามีแล้ว)
        fcomp = fbody = None
        for o in root.allOccurrences:
            b = o.component.bRepBodies.itemByName('Floor_A')
            if b:
                fcomp, fbody = o.component, b
        if fcomp is None:
            raise RuntimeError('ไม่พบ Floor_A')
        if fcomp.sketches.itemByName('brush guard bolt holes') is None:
            for (nm, d, h, taper) in (('brush guard bolt holes', BOLT_D, FLOOR_T, None), ('brush guard countersinks', CSK_D, CSK_DEPTH, -0.785398)):
                sk = fcomp.sketches.add(fcomp.xYConstructionPlane)
                sk.name = nm
                for (x, y) in BOLTS:
                    sk.sketchCurves.sketchCircles.addByCenterRadius(sk.modelToSketchSpace(M(x, y, 0)), d / 20.0)
                col = adsk.core.ObjectCollection.create()
                for i in range(sk.profiles.count):
                    col.add(sk.profiles.item(i))
                ei = fcomp.features.extrudeFeatures.createInput(col, adsk.fusion.FeatureOperations.CutFeatureOperation)
                dd = adsk.fusion.DistanceExtentDefinition.create(VR(h / 10.0))
                if taper is None:
                    ei.setOneSideExtent(dd, adsk.fusion.ExtentDirections.PositiveExtentDirection)
                else:
                    ei.setOneSideExtent(dd, adsk.fusion.ExtentDirections.PositiveExtentDirection, VR(taper))
                ei.participantBodies = [fbody]
                fcomp.features.extrudeFeatures.add(ei)
        try:
            design.activateRootComponent()
        except Exception:
            pass
        if not globals().get('BRIDGE'):
            ui.messageBox('เพิ่มฝาครอบแปรงแล้ว\nr %.0f–%.0f, x %.0f–%.0f, ขอบหลังที่ φ %.0f° (y %.1f, z %.1f)'
                          % (R_IN, R_OUT, GX0, GX1, REAR_PHI, AX_Y + R_IN * math.sin(a), AX_Z - R_IN * math.cos(a)))
    except Exception:
        if ui:
            ui.messageBox('ผิดพลาด:\n{}'.format(traceback.format_exc()))
