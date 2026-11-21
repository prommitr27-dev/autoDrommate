# autoDrommate — จุดยึดสายรัด (cable tie anchor) บนชั้นบน ตามแนวเดินสาย 13 (2026-11-22) รันซ้ำได้
# ก้อนพิมพ์ติดผิวชั้นบน 8 x 6 สูง 4 (z 49–53) มีอุโมงค์ 4.2 x 1.8 ให้สายรัด 3.6 x 1.2 [สเปก สายรัดเล็ก] ลอดแล้วรัดมัดสายที่วางบนก้อน
#   ไม่เจาะทะลุชั้น (ใต้ชั้นมีแบต/MDD3A/แปรง) → ไม่มีอะไรข้างล่างโดน
#   อุโมงค์ติดผิวชั้น (พื้นอุโมงค์ = ผิวชั้น) → เพดานอุโมงค์เป็นสะพาน 4.2 mm พิมพ์ได้ไม่ต้อง support
# ตำแหน่ง (เลี่ยง: Pi x 30–115 y 150–206, โซน buck x 38–90 y 12–107, ESP32 x 158–211 y 12–80, เสาฝา (100,77) (150,77) Ø8,
#   แผงเซอร์โว x 105–145 y 38–98, ช่องสาย W1 x 112–138 y 98–112, รางฟิวส์ x 94–140 y 214–238, หลุมแม่เหล็ก, รอยต่อชั้น y 120–140):
#   T1 (155, 95)  มัด W1 → ESP32 (สาย PWM/encoder/IMU) วิ่งตาม x → อุโมงค์ตาม y
#   T2 (100, 108) มัดไฟจาก buck ลง W1 (6 V MDD3A) และสายหลักจากท้าย → อุโมงค์ตาม x
#   T3 (125, 150) มัดสายไฟหลักท้าย → หน้า (ข้างขวาของ Pi) → อุโมงค์ตาม x
#   T4 (125, 190) จุดเดียวกัน ช่วงท้าย → อุโมงค์ตาม x
import traceback
import adsk.core
import adsk.fusion

TIES = [(155.0, 95.0, 'y', 'Deck_Front'), (100.0, 108.0, 'x', 'Deck_Front'),
        (125.0, 150.0, 'x', 'Deck_Rear'), (125.0, 190.0, 'x', 'Deck_Rear')]
L_TUN, L_WIRE, H = 8.0, 6.0, 4.0
TW, TH = 4.2, 1.8
Z0 = 49.0
TAG = 'tie_anchors_v1'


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

        by_deck = {}
        for (x, y, d, deck) in TIES:
            if d == 'x':     # อุโมงค์ตาม x, มัดสายวิ่งตาม y
                blk = box(x - L_TUN / 2, y - L_WIRE / 2, Z0 - 0.5, x + L_TUN / 2, y + L_WIRE / 2, Z0 + H)
                tun = box(x - L_TUN / 2 - 1, y - TW / 2, Z0, x + L_TUN / 2 + 1, y + TW / 2, Z0 + TH)
            else:
                blk = box(x - L_WIRE / 2, y - L_TUN / 2, Z0 - 0.5, x + L_WIRE / 2, y + L_TUN / 2, Z0 + H)
                tun = box(x - TW / 2, y - L_TUN / 2 - 1, Z0, x + TW / 2, y + L_TUN / 2 + 1, Z0 + TH)
            tbm.booleanOperation(blk, tun, DIF)
            by_deck.setdefault(deck, []).append(blk)

        for deck, solids in by_deck.items():
            c = b = None
            for occ in root.allOccurrences:
                bb = occ.component.bRepBodies.itemByName(deck)
                if bb:
                    c, b = occ.component, bb
                    break
            if b is None:
                raise RuntimeError('ไม่พบ ' + deck)
            if c.attributes.itemByName('autoDrommate', TAG):
                msg.append('%s: ทำไปแล้ว (ข้าม)' % deck)
                continue
            v0 = b.volume
            bf = c.features.baseFeatures.add()
            bf.startEdit()
            try:
                for i, s in enumerate(solids):
                    c.bRepBodies.add(s, bf).name = 'tie anchor tool %d' % i
            finally:
                bf.finishEdit()
            col = adsk.core.ObjectCollection.create()
            for i in range(len(solids)):
                col.add(c.bRepBodies.itemByName('tie anchor tool %d' % i))
            ci = c.features.combineFeatures.createInput(b, col)
            ci.operation = FO.JoinFeatureOperation
            c.features.combineFeatures.add(ci)
            c.attributes.add('autoDrommate', TAG, '1')
            b2 = c.bRepBodies.itemByName(deck)
            msg.append('%s: จุดยึดสายรัด %d จุด เนื้อเพิ่ม %.0f mm3, bodies %d' % (deck, len(solids), (b2.volume - v0) * 1000.0, c.bRepBodies.count))
        globals()['LAST_MSG'] = '\n'.join(msg)
        if not globals().get('BRIDGE'):
            ui.messageBox('\n'.join(msg))
    except Exception:
        if globals().get('BRIDGE'):
            raise
        if ui:
            ui.messageBox('ผิดพลาด:\n{}'.format(traceback.format_exc()))
