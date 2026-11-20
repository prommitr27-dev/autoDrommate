# autoDrommate — ขยายช่องหลบล้อในพื้น A (Joo 2026-11-20 "ขยาย") รันซ้ำได้
# เดิม: บาก x ถึง 30 (ขวา 220), ยาว y 110 ± 35.5 → ยางห่างพื้น A แค่ 1.75 mm [จริง: วัดใน Fusion] (จุดอื่น ≥ 4)
# ใหม่: ยาว y 110 ± 37.5 (รัศมียาง ~34 → เหลือ ~3.5), ด้านข้าง x ถึง 31.0 ตลอดแนว (ยาง x ≤ 28.3 → 2.7)
#       และ x ถึง 32.5 นอกช่วง bracket มอเตอร์ (y < 95 และ y > 125 → 4.2) — ช่วง bracket (y 96.8-123.2, x ≥ 33) เหลือผนังบ่า ≥ 1.8
# แผงกันมอง (ปลาย y 70.4-72 / 148-149.6) อยู่นอกช่วงตัด
import traceback
import adsk.core
import adsk.fusion

AY, HALF = 110.0, 37.5
CUTS_L = [(25.0 - 1.0, AY - HALF, 31.0, AY + HALF), (25.0 - 1.0, AY - HALF, 32.5, 95.0), (25.0 - 1.0, 125.0, 32.5, AY + HALF)]
CUTS = CUTS_L + [(250.0 - x1, y0, 250.0 - x0, y1) for (x0, y0, x1, y1) in CUTS_L]
TAG = 'wheel_notch_v2'


def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        design = adsk.fusion.Design.cast(app.activeProduct)
        root = design.rootComponent
        tbm = adsk.fusion.TemporaryBRepManager.get()
        FO = adsk.fusion.FeatureOperations
        c = b = None
        for occ in root.allOccurrences:
            bb = occ.component.bRepBodies.itemByName('Floor_A')
            if bb:
                c, b = occ.component, bb
                break
        if b is None:
            raise RuntimeError('ไม่พบ Floor_A')
        if c.attributes.itemByName('autoDrommate', TAG):
            globals()['LAST_MSG'] = 'Floor_A: ขยายช่องล้อไปแล้ว (ข้าม)'
            return
        v0 = b.volume

        def box(x0, y0, z0, x1, y1, z1):
            ctr = adsk.core.Point3D.create((x0 + x1) / 20.0, -(y0 + y1) / 20.0, (z0 + z1) / 20.0)
            return tbm.createBox(adsk.core.OrientedBoundingBox3D.create(ctr, adsk.core.Vector3D.create(1, 0, 0),
                                 adsk.core.Vector3D.create(0, 1, 0), (x1 - x0) / 10.0, (y1 - y0) / 10.0, (z1 - z0) / 10.0))
        tool = None
        for (x0, y0, x1, y1) in CUTS:
            t = box(x0, y0, -1.0, x1, y1, 31.0)
            if tool is None:
                tool = t
            else:
                tbm.booleanOperation(tool, t, adsk.fusion.BooleanTypes.UnionBooleanType)
        bf = c.features.baseFeatures.add()
        bf.startEdit()
        try:
            c.bRepBodies.add(tool, bf).name = 'wheel notch v2 tool'
        finally:
            bf.finishEdit()
        tb = c.bRepBodies.itemByName('wheel notch v2 tool')
        col = adsk.core.ObjectCollection.create()
        col.add(tb)
        ci = c.features.combineFeatures.createInput(b, col)
        ci.operation = FO.CutFeatureOperation
        c.features.combineFeatures.add(ci)
        c.attributes.add('autoDrommate', TAG, '1')
        b2 = c.bRepBodies.itemByName('Floor_A')
        globals()['LAST_MSG'] = 'Floor_A: ขยายช่องล้อ เนื้อลด %.0f mm3, bodies ใน component %d' % ((v0 - b2.volume) * 1000.0, c.bRepBodies.count)
        if not globals().get('BRIDGE'):
            ui.messageBox(globals()['LAST_MSG'])
    except Exception:
        if globals().get('BRIDGE'):
            raise
        if ui:
            ui.messageBox('ผิดพลาด:\n{}'.format(traceback.format_exc()))
