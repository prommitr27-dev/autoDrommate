# autoDrommate — ขอบบนกระโปรงหนา 3 mm ปิดช่องระหว่างกระโปรงกับชั้นบน (Joo 2026-11-20 พร้อมภาพมุมท้ายซ้าย) รันซ้ำได้
# ช่องที่มองลงไปเห็นชั้นล่างได้ (ตามพิกัดในสคริปต์ AddSkirtV1/BuildUpperDeckV1/ReshapeCoverV2):
#   ท้าย: ขอบชั้นบน y 245 ↔ ผนังท้ายกระโปรง y 247.6 → ร่อง 2.6 mm ที่ x 25–61 และ 189–225; ↔ ฝาแบต y 246 → ร่อง 1 mm ที่ x 63–187
#   หน้า: ผนังหน้ากระโปรง y 2.4 ↔ ผนังฝาหน้า y 7.6 → ร่อง 5.2 mm ที่มุม x 22.6–43.5 และ 206.5–227.4 (ช่วงกลางมีปีกกระจังหน้าปิดแล้ว)
#   มุมหน้า: ผนังฝาหน้าส่วนล่าง (y 7.6–10, z 45–49) ถูกลบมุม 10 (ระนาบ x + y = 43.6) → เหลือช่องสามเหลี่ยมที่ x < ~34 ถึงขอบชั้นบน y 10
#     → ปีกมุมหน้าต่อถึง y 9.8, x ถึง 33.4 (x + y ≤ 43.2 ไม่ทับผนังฝา)
#   ข้าง: ผนังกระโปรง x 22.6–25 สูงแค่ z 45 → เห็นขอบชั้นบน z 45–49 โผล่ (ร่องลึก 2.4)
# แก้: ยกขอบบนกระโปรงขึ้นจนเสมอผิวบนชั้นบน (z 45–49) เป็นปลอกรอบรอยต่อ แล้วปีกด้านหน้า/ท้ายยื่นเข้าไปจนห่างขอบชั้นบน/ผนังฝา 0.2
#   (เผื่องานพิมพ์) → มองจากบนและจากข้างไม่เห็นช่อง ฝาบนวางที่ z 49 เหมือนเดิม
#   Joo บอก "หนา 3 mm": ผนังข้างคงหนา 2.4 เท่าผนังเดิม (ให้ผิวนอกเรียบต่อกัน) ปีกหน้า/ท้ายกว้าง 4.8–7.4 หนา 4 (เต็มความหนาชั้นบน)
#   ฝาแบต: ปีกติดตัวฝา (ดึงออกทาง +y ได้เหมือนเดิม), ปีกเริ่ม z 45 ไม่ทับเสาแม่เหล็ก x 61–69 / 181–189 (สูงถึง z 45)
import traceback
import adsk.core
import adsk.fusion

Z0, Z1, GAP = 45.0, 49.0, 0.2
CAPS = {
    'Skirt_RL': [(22.6, 245.0 + GAP, 63.0, 250.0), (22.6, 148.0, 25.0, 250.0)],
    'Skirt_RR': [(187.0, 245.0 + GAP, 227.4, 250.0), (225.0, 148.0, 227.4, 250.0)],
    'Skirt_FL': [(22.6, 0.0, 43.5, 7.6 - GAP), (22.6, 0.0, 25.0, 72.0), (22.6, 7.4, 33.4, 10.0 - GAP)],
    'Skirt_FR': [(206.5, 0.0, 227.4, 7.6 - GAP), (225.0, 0.0, 227.4, 72.0), (216.6, 7.4, 227.4, 10.0 - GAP)],
    'Battery_Door': [(63.2, 245.0 + GAP, 186.8, 250.0)],
}
TAG = 'skirt_caps_v1'


def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        design = adsk.fusion.Design.cast(app.activeProduct)
        root = design.rootComponent
        tbm = adsk.fusion.TemporaryBRepManager.get()
        FO = adsk.fusion.FeatureOperations
        msg = []

        def box(x0, y0, z0, x1, y1, z1):
            ctr = adsk.core.Point3D.create((x0 + x1) / 20.0, -(y0 + y1) / 20.0, (z0 + z1) / 20.0)
            return tbm.createBox(adsk.core.OrientedBoundingBox3D.create(ctr, adsk.core.Vector3D.create(1, 0, 0),
                                 adsk.core.Vector3D.create(0, 1, 0), (x1 - x0) / 10.0, (y1 - y0) / 10.0, (z1 - z0) / 10.0))

        for name, rects in CAPS.items():
            c = b = None
            for occ in root.allOccurrences:
                bb = occ.component.bRepBodies.itemByName(name)
                if bb:
                    c, b = occ.component, bb
                    break
            if b is None:
                raise RuntimeError('ไม่พบ ' + name)
            if c.attributes.itemByName('autoDrommate', TAG):
                msg.append('%s: ทำไปแล้ว (ข้าม)' % name)
                continue
            v0 = b.volume
            solids = []
            for (x0, y0, x1, y1) in rects:
                s = box(x0, y0, Z0, x1, y1, Z1)
                if name == 'Battery_Door':   # เติมช่วง z 44.8–45 ใต้ปีกเฉพาะบนตัวฝา (y ≥ 246) ให้ต่อเนื้อเดียวกัน
                    tbm.booleanOperation(s, box(x0, 246.0, 44.8 - 0.01, x1, y1, Z0 + 0.01), adsk.fusion.BooleanTypes.UnionBooleanType)
                else:                        # ซ้อนลงในเนื้อกระโปรง 0.01 ให้เชื่อมกัน
                    tbm.booleanOperation(s, box(x0, y0, Z0 - 0.01, x1, y1, Z0 + 0.01), adsk.fusion.BooleanTypes.UnionBooleanType)
                solids.append(s)
            bf = c.features.baseFeatures.add()
            bf.startEdit()
            try:
                for i, s in enumerate(solids):
                    c.bRepBodies.add(s, bf).name = 'cap tool %d' % i
            finally:
                bf.finishEdit()
            col = adsk.core.ObjectCollection.create()
            for i in range(len(solids)):
                col.add(c.bRepBodies.itemByName('cap tool %d' % i))
            ci = c.features.combineFeatures.createInput(b, col)
            ci.operation = FO.JoinFeatureOperation
            c.features.combineFeatures.add(ci)
            c.attributes.add('autoDrommate', TAG, '1')
            b2 = c.bRepBodies.itemByName(name)
            msg.append('%s: ปีกบน +%.0f mm3, bodies %d' % (name, (b2.volume - v0) * 1000.0, c.bRepBodies.count))
        globals()['LAST_MSG'] = '\n'.join(msg)
        if not globals().get('BRIDGE'):
            ui.messageBox('\n'.join(msg))
    except Exception:
        if globals().get('BRIDGE'):
            raise
        if ui:
            ui.messageBox('ผิดพลาด:\n{}'.format(traceback.format_exc()))
