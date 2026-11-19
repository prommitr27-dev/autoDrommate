# autoDrommate — แก้การชน: หน้าแปลนหลังของ Brush_Head_Holder v2 (x 34.5–44.5) ทับซี่ข้างพื้น A (x 44–47, y 40–94) 0.5 mm (Interference 17 mm³, 2026-11-19)
# ตัดหน้าแปลนทั้งสองให้จบที่ x 43.8 (เว้น 0.2 จากซี่) ; น็อต (38,y): รู 36.4–39.6, มุมน็อต M3 (AF 5.5 → 3.18) ถึง x 41.2 < 43.8 ✓
import traceback
import adsk.core
import adsk.fusion

X_CUT, FLOOR_T, FL_T = 43.8, 5.0, 4.0


def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        design = adsk.fusion.Design.cast(app.activeProduct)
        root = design.rootComponent
        M = lambda x, y, z: adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)
        comp = body = None
        for occ in root.allOccurrences:
            b = occ.component.bRepBodies.itemByName('Brush_Head_Holder')
            if b and occ.component.name.startswith('Brush_Head_Holder v2'):
                comp, body = occ.component, b
        if comp is None:
            raise RuntimeError('ไม่พบ Brush_Head_Holder v2')
        v0 = body.volume
        sk = comp.sketches.add(comp.xYConstructionPlane)
        sk.name = 'flange trim x43.8'
        z = 0.0
        for (y0, y1) in ((5.0, 21.0), (39.0, 55.0)):
            sk.sketchCurves.sketchLines.addTwoPointRectangle(sk.modelToSketchSpace(M(X_CUT, y0, z)), sk.modelToSketchSpace(M(50.0, y1, z)))
        col = adsk.core.ObjectCollection.create()
        for i in range(sk.profiles.count):
            col.add(sk.profiles.item(i))
        ei = comp.features.extrudeFeatures.createInput(col, adsk.fusion.FeatureOperations.CutFeatureOperation)
        ei.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(adsk.core.ValueInput.createByReal((FLOOR_T + FL_T + 1) / 10.0)),
                            adsk.fusion.ExtentDirections.PositiveExtentDirection)
        ei.participantBodies = [body]
        comp.features.extrudeFeatures.add(ei)
        try:
            design.activateRootComponent()
        except Exception:
            pass
        if not globals().get('BRIDGE'):
            ui.messageBox('ตัดหน้าแปลนตัวรับหัวถึง x %.1f\nปริมาตร %.3f → %.3f cm3' % (X_CUT, v0, body.volume))
    except Exception:
        if ui:
            ui.messageBox('ผิดพลาด:\n{}'.format(traceback.format_exc()))
