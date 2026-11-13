# autoDrommate — ช่องแบตบนพื้น B: ผนังนำ 3 ด้าน (ท้ายเปิดไว้ดึงแบตออกทางฝาท้าย) + ช่องร้อยสายรัด 2 ช่อง + แบตจำลอง
# แบต LiPo 3S 2200 ประมาณ 106 x 34 x 25 mm [สเปกทั่วไป, Joo ให้ประมาณเผื่อ] → ช่องใน 112 x 40 (เผื่อข้างละ 3)
import traceback
import adsk.core
import adsk.fusion

BAT = (106.0, 34.0, 25.0)          # ยาว (X) x กว้าง (Y) x สูง
IN_X0, IN_X1 = 69.0, 181.0         # ช่องใน 112
IN_Y0, IN_Y1 = 189.0, 229.0        # ช่องใน 40 (หน้า → ท้าย), ท้ายเปิด
WALL_T, WALL_H = 3.0, 15.0         # ผนังนำ สูง 15 (ครึ่งหนึ่งของแบต พอกันเลื่อน ไม่บังสาย)
FLOOR_T = 5.0
SLOT_W, SLOT_Y0, SLOT_Y1 = 3.0, 202.0, 222.0   # ช่องสายรัดตีนตุ๊กแก 20 mm (นอกผนัง ในส่วนพื้น B หนาเต็ม)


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

        def rects(c, z, rs, name):
            sk = c.sketches.add(zplane(c, z))
            sk.name = name
            for (x1, y1, x2, y2) in rs:
                sk.sketchCurves.sketchLines.addTwoPointRectangle(sk.modelToSketchSpace(M(x1, y1, z)), sk.modelToSketchSpace(M(x2, y2, z)))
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

        t = WALL_T
        walls = [
            (IN_X0 - t, IN_Y0 - t, IN_X1 + t, IN_Y0),      # ผนังหน้า (ตัวหยุด)
            (IN_X0 - t, IN_Y0, IN_X0, IN_Y1),              # ผนังซ้าย
            (IN_X1, IN_Y0, IN_X1 + t, IN_Y1),              # ผนังขวา
        ]
        ext(comp, rects(comp, FLOOR_T, walls, 'battery bay walls'), WALL_H, JOIN, body)
        slots = [(IN_X0 - t - 3 - SLOT_W, SLOT_Y0, IN_X0 - t - 3, SLOT_Y1),
                 (IN_X1 + t + 3, SLOT_Y0, IN_X1 + t + 3 + SLOT_W, SLOT_Y1)]
        ext(comp, rects(comp, 0.0, slots, 'strap slots'), FLOOR_T, CUT, body)

        # แบตจำลอง (ไว้เช็กชน/ระยะ)
        occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        c = occ.component
        c.name = 'LiPo_3S_2200 (est 106x34x25)'
        cx, cy = (IN_X0 + IN_X1) / 2, (IN_Y0 + IN_Y1) / 2
        ext(c, rects(c, FLOOR_T, [(cx - BAT[0] / 2, cy - BAT[1] / 2, cx + BAT[0] / 2, cy + BAT[1] / 2)], 'battery'), BAT[2], NEW)
        try:
            occ.isGrounded = True
        except Exception:
            pass
        if not globals().get('BRIDGE'):
            ui.messageBox('เพิ่มช่องแบต (ผนัง 3 ด้าน + ช่องสายรัด) และแบตจำลองแล้ว')
    except Exception:
        if ui:
            ui.messageBox('ผิดพลาด:\n{}'.format(traceback.format_exc()))
