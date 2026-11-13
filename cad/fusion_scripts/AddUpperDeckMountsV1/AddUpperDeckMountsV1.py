# autoDrommate — ผังชั้นบน v4 (Joo เห็นชอบ 2026-11-14): รางสวม buck 4 ตัว + รูยึดบอร์ดขยาย ESP32 บน Deck_Front
# buck ไม่มีระยะรูที่ยืนยันได้ (MINI560 ไม่มีรู [datasheet DE077]; XL4005 ไม่มีระยะรู [Quartz]) → รางข้างยาว 2 ข้าง + สายรัด
#   ราง: หนา 2 สูง 3 [สมมติ] เหนือชั้น, ช่องใน = บอร์ด + 0.2/ข้าง, ปลายเปิดไว้เดินสายขั้ว
#   ช่องสายรัด 5 (X) x 2.5 (Y) ทะลุชั้นบน ตรงกลางรางแต่ละข้าง (สายรัด 3.6 x 1.2)
# ESP32 บอร์ดขยาย 53.4 x 68.2, รู Ø3.4 x4 [โมเดลใน BASE (Assembly)] → รูชั้น Ø3.2 (M3), เสาทองเหลือง M3 สูง 8 [สมมติ]
#   วางมุมบอร์ด (158, 12) ด้านกว้างตาม X — ต้องเทียบบอร์ดจริงก่อนพิมพ์ (ถ้าบอร์ดจริงกลับด้าน แก้ ESP_FLIP)
import traceback
import adsk.core
import adsk.fusion

DECK_Z, DECK_T = 45.0, 4.0
RAIL_T, RAIL_H, CLR = 2.0, 3.0, 0.2
# (ชื่อ, x0, y0 ของช่องใน, ยาว X, กว้าง Y, ป้าย)
BUCKS = [
    ('XL4005', 42.0, 14.0, 43.18, 20.8, 'Quartz'),
    ('MINI560_Pi', 42.0, 42.0, 33.0, 18.0, 'datasheet รูปวาด'),
    ('MINI560_servo', 42.0, 66.6, 33.0, 18.0, 'datasheet รูปวาด'),
    ('Mini360', 42.0, 91.2, 17.0, 11.0, 'สมมติ ตาม layout'),
]
ESP_X0, ESP_Y0, ESP_W, ESP_L = 158.0, 12.0, 53.4, 68.2
ESP_HOLES = [(2.50, 13.68), (50.90, 15.39), (7.50, 66.20), (35.46, 66.20)]
ESP_FLIP = False
ESP_HOLE_D, ESP_STANDOFF = 3.2, 8.0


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
        comp = body = None
        for occ in root.allOccurrences:
            b = occ.component.bRepBodies.itemByName('Deck_Front')
            if b:
                comp, body = occ.component, b
        if comp is None:
            raise RuntimeError('ไม่พบ Deck_Front')

        def zplane(c, z):
            pi = c.constructionPlanes.createInput()
            pi.setByOffset(c.xYConstructionPlane, VR(z / 10.0))
            return c.constructionPlanes.add(pi)

        def sketch(c, z, name, rects=(), circles=()):
            sk = c.sketches.add(zplane(c, z))
            sk.name = name
            for (x0, y0, x1, y1) in rects:
                sk.sketchCurves.sketchLines.addTwoPointRectangle(sk.modelToSketchSpace(M(x0, y0, z)), sk.modelToSketchSpace(M(x1, y1, z)))
            for (x, y, d) in circles:
                sk.sketchCurves.sketchCircles.addByCenterRadius(sk.modelToSketchSpace(M(x, y, z)), d / 20.0)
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

        top = DECK_Z + DECK_T
        rails, slots, dummies = [], [], []
        for (name, x0, y0, L, W, tag) in BUCKS:
            iw, il = W + 2 * CLR, L + 2 * CLR
            xa, xb = x0, x0 + il
            ya, yb = y0, y0 + iw
            rails += [(xa, ya - RAIL_T, xb, ya), (xa, yb, xb, yb + RAIL_T)]
            xm = (xa + xb) / 2
            slots += [(xm - 2.5, ya - RAIL_T - 0.25, xm + 2.5, ya + 0.25), (xm - 2.5, yb - 0.25, xm + 2.5, yb + RAIL_T + 0.25)]
            dummies.append((name, xa + CLR, ya + CLR, xb - CLR, yb - CLR))
        ext(comp, sketch(comp, top, 'buck rails v4', rects=rails), RAIL_H, JOIN, body)
        ext(comp, sketch(comp, DECK_Z, 'buck zip-tie slots', rects=slots), DECK_T + RAIL_H, CUT, body)

        hp = []
        for (u, v) in ESP_HOLES:
            if ESP_FLIP:
                u = ESP_W - u
            hp.append((ESP_X0 + u, ESP_Y0 + v))
        ext(comp, sketch(comp, DECK_Z, 'ESP32 M3 holes', circles=[(x, y, ESP_HOLE_D) for (x, y) in hp]), DECK_T, CUT, body)

        occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        c = occ.component
        c.name = 'Upper deck boards v4 (dummies)'
        for (name, xa, ya, xb, yb) in dummies:
            ext(c, sketch(c, top, name, rects=[(xa, ya, xb, yb)]), 5.4 if 'MINI' in name else 14.0 if name == 'XL4005' else 4.0, NEW)
        ext(c, sketch(c, top + ESP_STANDOFF, 'ESP32 board', rects=[(ESP_X0, ESP_Y0, ESP_X0 + ESP_W, ESP_Y0 + ESP_L)]), 1.5, NEW)
        ext(c, sketch(c, top, 'ESP32 standoffs', circles=[(x, y, 5.0) for (x, y) in hp]), ESP_STANDOFF, NEW)
        try:
            occ.isGrounded = True
        except Exception:
            pass
        if not globals().get('BRIDGE'):
            ui.messageBox('รางสวม buck 4 ชุด + ช่องสายรัด + รู ESP32 บน Deck_Front แล้ว\nรู ESP32: ' + ', '.join('(%.2f,%.2f)' % p for p in hp))
    except Exception:
        if ui:
            ui.messageBox('ผิดพลาด:\n{}'.format(traceback.format_exc()))
