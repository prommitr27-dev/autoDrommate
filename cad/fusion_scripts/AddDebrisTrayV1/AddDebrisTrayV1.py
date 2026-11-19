# autoDrommate — ถาดเก็บขยะ + ลิ้นตักโค้ง (07 §21). Joo เลือก 2026-11-19: ถอดทางล่าง (คว่ำหุ่น ไขน็อตหัวมือหมุน 2 ตัว ถาดหล่นออก)
# ลิ้นตัก: เปลือกโค้งร่วมศูนย์กับแปรง r 21–23 (แปรง Ø40 → ห่าง 1 ให้ขนแปรงปัดเศษขึ้นตามโค้ง) ตัดล่างที่ z −9.5 (ห่างพื้น 0.5)
#   มุมเอียงที่ปากลิ้น ≈ 25° ; ยอดโค้ง φ≈100° ที่ y 50.7–52.6 → เศษตกหลังยอดลงถาด
#   สอดจากล่างได้ทั้งที่แปรงติดอยู่: ทุกจุดของโค้งอยู่ใต้แปรงในแนวดิ่ง หรืออยู่หลัง y 50 (ขอบหลังแปรง)
# ถาด: นอก x 47.5–202.5 (ช่องพื้น 47–203), y 51–91.5 (ช่องถึง 92), z −6..13 ; ผนัง/ก้น 1.6 ; จุใน ≈ 151.8 x 37.3 x 10 = 57 cm³
#   ต้องการ: เศษ 30 ชิ้น x 125 mm³ / 0.6 (บรรจุหลวม) = 6.3 cm³ → เผื่อ ~9 เท่า
# ยึด: หู 2 ข้าง z −3..0 ชนใต้พื้น (หยุดตอนดันขึ้น) + น็อตหัวมือหมุน M3x8 [สมมติ] เข้า heat-set M3 ในพื้น A ที่ (41,65) (209,65) รู Ø4.0 [สมมติ ตามขนาด insert]
# ทิศพิมพ์: ตะแคง (แกน x ตั้ง) หน้าตัด y–z คงที่ตลอดความยาว → ไม่มีส่วนยื่น ; ยาว 174 ≤ 200
import traceback
import adsk.core
import adsk.fusion

AX_Y, AX_Z = 30.0, 10.0
R_IN, R_OUT, LIP_Z, CREST_Z = 21.0, 23.0, -9.5, 13.0
SC_X0, SC_X1 = 48.5, 201.5
TX0, TX1, TY0, TY1, TZ0, TZ1, T = 47.5, 202.5, 51.0, 91.5, -6.0, 13.0, 1.6
FRONT_WALL_TOP = 4.0
TAB_Y0, TAB_Y1, TAB_T = 58.0, 72.0, 3.0
TABS = [(38.0, TX0, 41.0), (TX1, 212.0, 209.0)]   # (x0, x1, xhole)
HOLE_Y, BOLT_D, INSERT_D, FLOOR_T = 65.0, 3.2, 4.0, 5.0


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

        def add_part(name, solids_named):
            occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
            c = occ.component
            c.name = name
            bf = c.features.baseFeatures.add()
            bf.startEdit()
            try:
                for (n, s) in solids_named:
                    c.bRepBodies.add(s, bf).name = n
            finally:
                bf.finishEdit()
            try:
                occ.isGrounded = True
            except Exception:
                pass
            return occ

        # 0) รันซ้ำ: ลบถาดรุ่นก่อน
        removed = []
        for occ in [o for o in root.occurrences]:
            cn = occ.component.name
            if cn.startswith('Debris_Tray') or cn.startswith('Tray screws'):
                removed.append(cn)
                occ.deleteMe()

        # 1) พื้น A: รู heat-set M3 สองรู (ข้ามถ้ามีแล้ว)
        fcomp = fbody = None
        for occ in root.allOccurrences:
            b = occ.component.bRepBodies.itemByName('Floor_A')
            if b:
                fcomp, fbody = occ.component, b
        if fcomp is None:
            raise RuntimeError('ไม่พบ Floor_A')
        if fcomp.sketches.itemByName('tray heat-set holes') is None:
            sk = fcomp.sketches.add(fcomp.xYConstructionPlane)
            sk.name = 'tray heat-set holes'
            for (_, _, xh) in TABS:
                sk.sketchCurves.sketchCircles.addByCenterRadius(sk.modelToSketchSpace(M(xh, HOLE_Y, 0)), INSERT_D / 20.0)
            col = adsk.core.ObjectCollection.create()
            for i in range(sk.profiles.count):
                col.add(sk.profiles.item(i))
            ei = fcomp.features.extrudeFeatures.createInput(col, adsk.fusion.FeatureOperations.CutFeatureOperation)
            ei.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(VR(FLOOR_T / 10.0)), adsk.fusion.ExtentDirections.PositiveExtentDirection)
            ei.participantBodies = [fbody]
            fcomp.features.extrudeFeatures.add(ei)

        # 2) ถาด + ลิ้นตัก (ชิ้นพิมพ์ชิ้นเดียว)
        tray = box(TX0, TY0, TZ0, TX1, TY1, TZ1)
        tb.booleanOperation(tray, box(TX0 + T, TY0 + T, TZ0 + T, TX1 - T, TY1 - T, TZ1 + 1), DIF)
        tb.booleanOperation(tray, box(TX0 + T, TY0 - 1, FRONT_WALL_TOP, TX1 - T, TY0 + T + 0.01, TZ1 + 1), DIF)   # ผนังหน้าเตี้ย ให้เศษข้ามยอดโค้งลงถาด
        arc = xcyl(SC_X0, SC_X1, R_OUT * 2)
        tb.booleanOperation(arc, xcyl(SC_X0 - 1, SC_X1 + 1, R_IN * 2), DIF)
        tb.booleanOperation(arc, box(SC_X0 - 1, AX_Y, LIP_Z, SC_X1 + 1, AX_Y + R_OUT + 1, CREST_Z), INT)
        tb.booleanOperation(tray, arc, UNI)
        for (x0, x1, xh) in TABS:
            tb.booleanOperation(tray, box(x0, TAB_Y0, -TAB_T, x1, TAB_Y1, 0.0), UNI)
            tb.booleanOperation(tray, zcyl(xh, HOLE_Y, -TAB_T - 1, 1.0, BOLT_D), DIF)
        add_part('Debris_Tray v1', [('Debris_Tray', tray)])

        # 3) ชิ้นจำลอง (ของซื้อ): น็อตหัวมือหมุน M3x8 หัว Ø10x4 [สมมติ] + heat-set M3 Ø4.6x4 [สมมติ]
        parts = []
        for (_, _, xh) in TABS:
            s = zcyl(xh, HOLE_Y, -TAB_T - 4.0, -TAB_T, 10.0)
            tb.booleanOperation(s, zcyl(xh, HOLE_Y, -TAB_T, -TAB_T + 8.0, 3.0), UNI)
            parts.append(('thumb screw M3x8 @x%.0f' % xh, s))
            parts.append(('heat-set M3 @x%.0f' % xh, zcyl(xh, HOLE_Y, 0.0, 4.0, 4.6)))
        add_part('Tray screws + inserts (dummy)', parts)
        try:
            design.activateRootComponent()
        except Exception:
            pass
        if not globals().get('BRIDGE'):
            ui.messageBox('เพิ่มถาดเก็บขยะ + ลิ้นตักแล้ว\nลบรุ่นก่อน: %s\nถาด x %.1f–%.1f y %.1f–%.1f z %.1f–%.1f, ปากลิ้น z %.1f'
                          % (', '.join(removed) or '-', TX0, TX1, TY0, TY1, TZ0, TZ1, LIP_Z))
    except Exception:
        if ui:
            ui.messageBox('ผิดพลาด:\n{}'.format(traceback.format_exc()))
