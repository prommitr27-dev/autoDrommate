# autoDrommate — เสารองชั้นบน M3 x 40 (ทองเหลือง 6 เหลี่ยม) 6 ต้น: เจาะรูในพื้น A/B + ชั้นบน และใส่โมเดลเสา
# ใช้กับแบบที่มี Floor_A, Floor_B, Deck_Front, Deck_Rear แล้ว (07 หัวข้อ 9)
import traceback
import adsk.core
import adsk.fusion

POSTS = [(32, 60), (218, 60), (45, 150), (205, 150), (45, 235), (205, 235)]  # (x, ระยะจากหน้า) mm
FLOOR_T, DECK_Z, DECK_T = 5.0, 45.0, 4.0
BOLT_D, CSK_D, CSK_DEPTH, POST_AF = 3.4, 6.3, 1.5, 5.5


def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        design = adsk.fusion.Design.cast(app.activeProduct)
        root = design.rootComponent
        VR = adsk.core.ValueInput.createByReal
        VS = adsk.core.ValueInput.createByString
        CUT = adsk.fusion.FeatureOperations.CutFeatureOperation
        NEW = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
        POS = adsk.fusion.ExtentDirections.PositiveExtentDirection
        M = lambda x, y, z: adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)

        bodies = {}
        for occ in root.allOccurrences:
            for b in occ.component.bRepBodies:
                if b.name in ('Floor_A', 'Floor_B', 'Deck_Front', 'Deck_Rear'):
                    bodies[b.name] = (occ.component, b)
        missing = {'Floor_A', 'Floor_B', 'Deck_Front', 'Deck_Rear'} - set(bodies)
        if missing:
            raise RuntimeError('ไม่พบ body: %s' % ', '.join(sorted(missing)))

        def inside(b, x, y):
            bb = b.boundingBox
            X, Y = x / 10.0, -y / 10.0
            return bb.minPoint.x < X < bb.maxPoint.x and bb.minPoint.y < Y < bb.maxPoint.y

        def zplane(comp, z):
            pi = comp.constructionPlanes.createInput()
            pi.setByOffset(comp.xYConstructionPlane, VR(z / 10.0))
            return comp.constructionPlanes.add(pi)

        def cut_circles(comp, body, z, pts, d, depth, taper=None, name=''):
            sk = comp.sketches.add(zplane(comp, z))
            sk.name = name
            for (x, y) in pts:
                sk.sketchCurves.sketchCircles.addByCenterRadius(sk.modelToSketchSpace(M(x, y, z)), d / 20.0)
            col = adsk.core.ObjectCollection.create()
            for i in range(sk.profiles.count):
                col.add(sk.profiles.item(i))
            ei = comp.features.extrudeFeatures.createInput(col, CUT)
            ext = adsk.fusion.DistanceExtentDefinition.create(VR(depth / 10.0))
            if taper:
                ei.setOneSideExtent(ext, POS, VS(taper))
            else:
                ei.setOneSideExtent(ext, POS)
            ei.participantBodies = [body]
            comp.features.extrudeFeatures.add(ei)

        for name, z0, t, csk in (('Floor_A', 0.0, FLOOR_T, True), ('Floor_B', 0.0, FLOOR_T, True),
                                 ('Deck_Front', DECK_Z, DECK_T, False), ('Deck_Rear', DECK_Z, DECK_T, False)):
            comp, b = bodies[name]
            pts = [p for p in POSTS if inside(b, *p)]
            if not pts:
                continue
            cut_circles(comp, b, z0, pts, BOLT_D, t, name='standoff holes')
            if csk:
                cut_circles(comp, b, z0, pts, CSK_D, CSK_DEPTH, '-45 deg', 'standoff countersinks (ใต้พื้น)')

        # โมเดลเสา (6 เหลี่ยมประมาณเป็นทรงกระบอก ⌀ ข้ามมุม) จากผิวบนพื้นถึงใต้ชั้นบน
        occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        c = occ.component
        c.name = 'Standoffs_M3x40 x6'
        sk = c.sketches.add(zplane(c, FLOOR_T))
        across_corners = POST_AF / 0.866
        for (x, y) in POSTS:
            sk.sketchCurves.sketchCircles.addByCenterRadius(sk.modelToSketchSpace(M(x, y, FLOOR_T)), across_corners / 20.0)
        col = adsk.core.ObjectCollection.create()
        for i in range(sk.profiles.count):
            col.add(sk.profiles.item(i))
        ei = c.features.extrudeFeatures.createInput(col, NEW)
        ei.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(VR((DECK_Z - FLOOR_T) / 10.0)), POS)
        c.features.extrudeFeatures.add(ei)
        try:
            occ.isGrounded = True
        except Exception:
            pass
        if not globals().get('BRIDGE'):
            ui.messageBox('เพิ่มเสารอง M3 x 40 จำนวน 6 ต้น + รูแล้ว')
    except Exception:
        if ui:
            ui.messageBox('ผิดพลาด:\n{}'.format(traceback.format_exc()))
