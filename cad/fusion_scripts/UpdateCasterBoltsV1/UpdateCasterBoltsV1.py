# autoDrommate — ล้อประคอง CY-15A: เปลี่ยนจากเม็ดฝังร้อน M4 เป็น น็อตตัวผู้ + ตัวเมีย (Joo 2026-11-14)
# - รู M4 ทะลุ Ø4.2 (ตามแนวที่ Joo ใช้ M3 = 3.2 คือ +0.2)
# - ช่องฝังน็อตตัวเมีย nyloc M4 หกเหลี่ยมใต้พื้น: AF 7 + 0.2 = 7.2, ลึก 5.5 (nyloc M4 สูง 5.0 [สเปก DIN 985])
#   → น็อตจมใต้ผิว ไม่ยื่นลงพื้น, เนื้อเหลือเหนือช่อง 11 − 5.5 = 5.5 mm
# - น็อตตัวผู้ M4x12 หัวกลม: ปลายอยู่ z 11.8 − 12 = −0.2 (ยื่นใต้พื้น 0.2 mm, ดินอยู่ −10) ทะลุ nyloc ✓
import math
import traceback
import adsk.core
import adsk.fusion

CX, CY, PITCH = 125.0, 230.0, 40.0
BOLT_D, NUT_AF, TRAP_H = 4.2, 7.2, 5.5


def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        design = adsk.fusion.Design.cast(app.activeProduct)
        root = design.rootComponent
        VR = adsk.core.ValueInput.createByReal
        CUT = adsk.fusion.FeatureOperations.CutFeatureOperation
        POS = adsk.fusion.ExtentDirections.PositiveExtentDirection
        M = lambda x, y, z: adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)
        comp = body = None
        for occ in root.allOccurrences:
            b = occ.component.bRepBodies.itemByName('Floor_B')
            if b:
                comp, body = occ.component, b
        if comp is None:
            raise RuntimeError('ไม่พบ Floor_B')
        msg = []
        # 1) วงกลมรูเม็ดฝังเดิม Ø5.6 (z 3→11) → Ø4.2
        n = 0
        for i in range(comp.sketches.count):
            sk = comp.sketches.item(i)
            if sk.name.startswith('caster M4 inserts'):
                for j in range(sk.sketchCurves.sketchCircles.count):
                    c = sk.sketchCurves.sketchCircles.item(j)
                    if abs(c.radius - 0.28) < 1e-4:
                        c.radius = BOLT_D / 20.0
                        n += 1
        msg.append('รูเดิม Ø5.6 → Ø4.2: %d วง (ควรเป็น 2)' % n)
        if n != 2:
            raise RuntimeError('ไม่พบวงกลม Ø5.6 2 วงในสเก็ตช์ caster M4 inserts — หยุดก่อน')

        def cut_from_bottom(name, draw, depth):
            sk = comp.sketches.add(comp.xYConstructionPlane)
            sk.name = name
            draw(sk)
            col = adsk.core.ObjectCollection.create()
            for i in range(sk.profiles.count):
                col.add(sk.profiles.item(i))
            ei = comp.features.extrudeFeatures.createInput(col, CUT)
            ei.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(VR(depth / 10.0)), POS)
            ei.participantBodies = [body]
            comp.features.extrudeFeatures.add(ei)

        pts = [(CX - PITCH / 2, CY), (CX + PITCH / 2, CY)]

        def hexes(sk):
            r = NUT_AF / math.sqrt(3)       # รัศมีมุม = AF / √3
            L = sk.sketchCurves.sketchLines
            for (x, y) in pts:
                v = [sk.modelToSketchSpace(M(x + r * math.cos(math.radians(60 * k)), y + r * math.sin(math.radians(60 * k)), 0)) for k in range(6)]
                for k in range(6):
                    L.addByTwoPoints(v[k], v[(k + 1) % 6])

        def circles(sk):
            for (x, y) in pts:
                sk.sketchCurves.sketchCircles.addByCenterRadius(sk.modelToSketchSpace(M(x, y, 0)), BOLT_D / 20.0)

        # 2) ต่อรู Ø4.2 จาก z0 ถึง z3 ให้ทะลุ แล้ว 3) ช่องฝังน็อตหกเหลี่ยมลึก 5.5
        cut_from_bottom('caster M4 bolt holes (z0-3)', circles, 3.0)
        cut_from_bottom('caster M4 nyloc traps', hexes, TRAP_H)
        msg.append('เพิ่มรูทะลุ Ø4.2 + ช่องน็อตหกเหลี่ยม AF 7.2 ลึก 5.5 ใต้พื้น')
        bad = []
        for i in range(design.timeline.count):
            it = design.timeline.item(i)
            try:
                if it.healthState != adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState:
                    bad.append('%d %s' % (i, it.name))
            except Exception:
                pass
        msg.append('timeline ไม่ปกติ: ' + (', '.join(bad) if bad else 'ไม่มี'))
        if not globals().get('BRIDGE'):
            ui.messageBox('\n'.join(msg))
    except Exception:
        if ui:
            ui.messageBox('ผิดพลาด:\n{}'.format(traceback.format_exc()))
