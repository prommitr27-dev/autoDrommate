# autoDrommate — ช่องเปิดชุดแปรง+ถาดในพื้น A + ซี่เสริมแรง + แปรง/N20 จำลอง (คำนวณใน 07 §18)
# แปรง Ø40 ยาวตัว 150 (รวมปลาย 160) [จริง จากโมเดลเก่า]; ใต้พื้นสูงจากดิน 10 → แกนแปรง z = 20 − 10 = 10 (ขนแตะดินพอดี)
#   → หัว 10 x 10 และตัว N20 (สูง 10) วางบนผิวพื้น (z 5) ได้พอดี (5 + 10/2 = 10)
# ช่องเปิดเดียว x 47–203, y 8.5–92: แปรง (y 30 ± 19.4 ที่ผิวบนพื้น + เผื่อ 2) และถาดเก็บที่ต้องห้อยทะลุพื้น
# ซี่: หน้า y 0–3 สูง 10 ตลอดกว้าง; ข้างช่อง x 44–47 และ 203–206, y 40–94 สูง 10 (ลดการแอ่นของราง 10 เท่า)
import traceback
import adsk.core
import adsk.fusion

FLOOR_T = 5.0
WIN = (47.0, 8.5, 203.0, 92.0)
RIB_H = 10.0
RIBS = [(25.0, 0.0, 225.0, 3.0), (44.0, 40.0, 47.0, 94.0), (203.0, 40.0, 206.0, 94.0)]
BR_Y, BR_Z, BR_R = 30.0, 10.0, 20.0
BR_X0, BR_X1 = 50.0, 200.0
N20 = (210.0, 236.0, 12.0, 10.0)      # x0, x1, กว้าง Y, สูง Z (ตัว+เกียร์ ~26 [โมเดล 36.24 รวมเพลา])


def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        design = adsk.fusion.Design.cast(app.activeProduct)
        root = design.rootComponent
        VR = adsk.core.ValueInput.createByReal
        JOIN = adsk.fusion.FeatureOperations.JoinFeatureOperation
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
            if z == 0:
                return c.xYConstructionPlane
            pi = c.constructionPlanes.createInput()
            pi.setByOffset(c.xYConstructionPlane, VR(z / 10.0))
            return c.constructionPlanes.add(pi)

        def rects(c, z, name, rs):
            sk = c.sketches.add(zplane(c, z))
            sk.name = name
            for (x0, y0, x1, y1) in rs:
                sk.sketchCurves.sketchLines.addTwoPointRectangle(sk.modelToSketchSpace(M(x0, y0, z)), sk.modelToSketchSpace(M(x1, y1, z)))
            col = adsk.core.ObjectCollection.create()
            for i in range(sk.profiles.count):
                col.add(sk.profiles.item(i))
            return col

        def ext(c, col, h, op, b):
            ei = c.features.extrudeFeatures.createInput(col, op)
            ei.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(VR(h / 10.0)), POS)
            ei.participantBodies = [b]
            return c.features.extrudeFeatures.add(ei)

        ext(comp, rects(comp, 0.0, 'brush + tray window', [WIN]), FLOOR_T, CUT, body)
        ext(comp, rects(comp, FLOOR_T, 'front + rail ribs', RIBS), RIB_H, JOIN, body)

        occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        c = occ.component
        c.name = 'Brush D40x150 + N20 (dummy)'
        tb = adsk.fusion.TemporaryBRepManager.get()
        solids = [
            tb.createCylinderOrCone(M(BR_X0, BR_Y, BR_Z), BR_R / 10.0, M(BR_X1, BR_Y, BR_Z), BR_R / 10.0),
            tb.createCylinderOrCone(M(BR_X1, BR_Y, BR_Z), 0.25, M(BR_X1 + 5, BR_Y, BR_Z), 0.25),          # บ่า Ø5 ฝั่งมอเตอร์
            tb.createCylinderOrCone(M(BR_X1 + 5, BR_Y, BR_Z), 0.15, M(N20[0], BR_Y, BR_Z), 0.15),         # เพลา N20 Ø3
        ]
        def box(x0, x1, wy, hz):
            obb = adsk.core.OrientedBoundingBox3D.create(
                M((x0 + x1) / 2, BR_Y, BR_Z), adsk.core.Vector3D.create(1, 0, 0), adsk.core.Vector3D.create(0, 1, 0),
                (x1 - x0) / 10.0, wy / 10.0, hz / 10.0)
            return tb.createBox(obb)
        solids.append(box(N20[0], N20[1], N20[2], N20[3]))
        solids.append(box(BR_X0 - 5, BR_X0, 10.0, 10.0))        # หัวสี่เหลี่ยม 10 x 10 [Joo] ยาว 5 [สมมติ รอ Joo]
        bf = c.features.baseFeatures.add()
        bf.startEdit()
        names = ['brush', 'boss', 'N20 shaft', 'N20 body', 'square cap 10x10']
        for s, n in zip(solids, names):
            nb = c.bRepBodies.add(s, bf)
            nb.name = n
        bf.finishEdit()
        try:
            occ.isGrounded = True
        except Exception:
            pass
        bad = []
        for i in range(design.timeline.count):
            it = design.timeline.item(i)
            try:
                if it.healthState != adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState:
                    bad.append('%d %s' % (i, it.name))
            except Exception:
                pass
        if not globals().get('BRIDGE'):
            ui.messageBox('ตัดช่องแปรง+ถาด x 47–203, y 8.5–92 + ซี่ 3 เส้น + แปรง/N20 จำลองแล้ว\ntimeline ไม่ปกติ: ' + (', '.join(bad) if bad else 'ไม่มี'))
    except Exception:
        if ui:
            ui.messageBox('ผิดพลาด:\n{}'.format(traceback.format_exc()))
