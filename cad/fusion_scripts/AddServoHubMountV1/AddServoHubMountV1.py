# autoDrommate — ที่ยึดแผงเซอร์โว (13 §3) บน Deck_Front ใต้รูร้อยสาย Pan-Tilt ของฝาหน้า (x 110–140, y 67–87) รันซ้ำได้
# แผงเซอร์โว = แผ่นปรุ 4 x 6 cm: ขา 3 ขา x2 (ปลั๊กเซอร์โว MG996R เสียบได้ ถอดได้ตอนยกฝาหน้า), C 1000 µF (05), V+ จาก MINI560 servo, สัญญาณจาก ESP32
#   ขนาดแผ่นปรุ 40 x 60, รู Ø2 ห่างขอบ 2 → ระยะรู 36 x 56 [สมมติ: แผ่นปรุ 4x6 ทั่วไป ต้องวัดแผ่นจริง]
# ตำแหน่ง: x 105–145 (ระหว่างเสาฝา Ø8 ที่ x 100 / 150 → ห่างเสา 0.5), y 38–98 (หลังกล้องนำทาง y ≤ 36.5, หน้าช่อง W1 y ≥ 98)
#   ใต้ชั้นตรงนี้คือฝาครอบแปรง (z ≤ 34) → หัวน็อตใต้ชั้น z 41–45 ไม่ชน
# ยึด: เสาพิมพ์ Ø5 สูง 5 x4 รู Ø2.2 ทะลุชั้น, M2x12 หัวจมจากใต้ชั้น (ใส่ก่อนประกอบชั้นบน) + น็อต M2 บนแผ่น
#   (แบบเดียวกับที่ยึด IMU: น็อตตัวเมีย ไม่ใช้สกรูเกลียวปล่อย)
import traceback
import adsk.core
import adsk.fusion

BX0, BY0, BW, BL, HOLE_IN = 105.0, 38.0, 40.0, 60.0, 2.0
POST_D, POST_H, HOLE_D = 5.0, 5.0, 2.2
DECK_TOP, DECK_Z = 49.0, 45.0
PTS = [(BX0 + HOLE_IN, BY0 + HOLE_IN), (BX0 + BW - HOLE_IN, BY0 + HOLE_IN),
       (BX0 + HOLE_IN, BY0 + BL - HOLE_IN), (BX0 + BW - HOLE_IN, BY0 + BL - HOLE_IN)]
TAG = 'servo_hub_v1'


def M(x, y, z):
    return adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)


def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        design = adsk.fusion.Design.cast(app.activeProduct)
        root = design.rootComponent
        tbm = adsk.fusion.TemporaryBRepManager.get()
        FO = adsk.fusion.FeatureOperations
        UNI = adsk.fusion.BooleanTypes.UnionBooleanType
        DIF = adsk.fusion.BooleanTypes.DifferenceBooleanType
        msg = []

        def box(x0, y0, z0, x1, y1, z1):
            ctr = adsk.core.Point3D.create((x0 + x1) / 20.0, -(y0 + y1) / 20.0, (z0 + z1) / 20.0)
            return tbm.createBox(adsk.core.OrientedBoundingBox3D.create(ctr, adsk.core.Vector3D.create(1, 0, 0),
                                 adsk.core.Vector3D.create(0, 1, 0), (x1 - x0) / 10.0, (y1 - y0) / 10.0, (z1 - z0) / 10.0))

        def cyl(x, y, z0, z1, d):
            return tbm.createCylinderOrCone(M(x, y, z0), d / 20.0, M(x, y, z1), d / 20.0)

        def cone(x, y, z0, z1, d0, d1):
            return tbm.createCylinderOrCone(M(x, y, z0), d0 / 20.0, M(x, y, z1), d1 / 20.0)

        def combine(c, b, solid, op, label):
            bf = c.features.baseFeatures.add()
            bf.startEdit()
            try:
                c.bRepBodies.add(solid, bf).name = label
            finally:
                bf.finishEdit()
            col = adsk.core.ObjectCollection.create()
            col.add(c.bRepBodies.itemByName(label))
            ci = c.features.combineFeatures.createInput(b, col)
            ci.operation = op
            c.features.combineFeatures.add(ci)

        c = b = None
        for occ in root.allOccurrences:
            bb = occ.component.bRepBodies.itemByName('Deck_Front')
            if bb:
                c, b = occ.component, bb
                break
        if b is None:
            raise RuntimeError('ไม่พบ Deck_Front')
        if c.attributes.itemByName('autoDrommate', TAG) is None:
            v0 = b.volume
            posts = None
            for (x, y) in PTS:
                p = cyl(x, y, DECK_TOP - 0.5, DECK_TOP + POST_H, POST_D)
                if posts is None:
                    posts = p
                else:
                    tbm.booleanOperation(posts, p, UNI)
            combine(c, b, posts, FO.JoinFeatureOperation, 'servo hub posts tool')
            holes = None
            for (x, y) in PTS:
                h = cyl(x, y, DECK_Z - 1.0, DECK_TOP + POST_H + 1.0, HOLE_D)
                tbm.booleanOperation(h, cone(x, y, DECK_Z - 0.01, DECK_Z + 1.2, 4.6, 2.2), UNI)   # หัวจม M2 จากใต้ชั้น (หัว Ø3.8 [สเปก ISO 10642])
                if holes is None:
                    holes = h
                else:
                    tbm.booleanOperation(holes, h, UNI)
            combine(c, c.bRepBodies.itemByName('Deck_Front'), holes, FO.CutFeatureOperation, 'servo hub holes tool')
            c.attributes.add('autoDrommate', TAG, '1')
            b2 = c.bRepBodies.itemByName('Deck_Front')
            msg.append('Deck_Front: เสาแผงเซอร์โว 4 ต้น เนื้อเพิ่ม %.0f mm3, bodies %d' % ((b2.volume - v0) * 1000.0, c.bRepBodies.count))
        else:
            msg.append('Deck_Front: ทำไปแล้ว (ข้าม)')

        name = 'Servo hub (dummy) v1'
        for occ in list(root.occurrences):
            if occ.component.name == name:
                occ.deleteMe()
        occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        dc = occ.component
        dc.name = name
        zb = DECK_TOP + POST_H
        board = box(BX0, BY0, zb, BX0 + BW, BY0 + BL, zb + 1.6)
        for (x, y) in PTS:
            tbm.booleanOperation(board, cyl(x, y, zb - 1, zb + 3, 2.0), DIF)
        parts = [('perfboard 40x60 [assumed]', board),
                 ('cap 1000uF D10x20 [assumed]', cyl(125.0, 52.0, zb + 1.6, zb + 21.6, 10.0)),
                 ('servo headers 3x2 [assumed]', box(117.5, 72.0, zb + 1.6, 132.5, 80.0, zb + 10.1))]
        bf = dc.features.baseFeatures.add()
        bf.startEdit()
        try:
            for (n, s) in parts:
                dc.bRepBodies.add(s, bf).name = n
        finally:
            bf.finishEdit()
        msg.append('ชิ้นจำลอง: แผ่นปรุ + C + ขาเสียบเซอร์โว')
        globals()['LAST_MSG'] = '\n'.join(msg)
        if not globals().get('BRIDGE'):
            ui.messageBox('\n'.join(msg))
    except Exception:
        if globals().get('BRIDGE'):
            raise
        if ui:
            ui.messageBox('ผิดพลาด:\n{}'.format(traceback.format_exc()))
