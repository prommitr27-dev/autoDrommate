# autoDrommate — สวิตช์หลัก KCD4 + ที่วางฟิวส์ (Joo 2026-11-20 "ฟิวส์กับสวิตช์ KCD4 ใส่มา") รันซ้ำได้
# ลำดับไฟ (05): แบต → XT60 → (ช่อง W2 ขึ้นชั้นบน) → ฟิวส์ 10 A → KCD4 → ปุ่มฉุกเฉิน → buck
# KCD4: รูยึดแผง 30 x 22 mm แบบกดล็อก [สเปก: ผู้ขาย KCD4 16 A 250 VAC], ขอบหน้า ~34 x 26, ตัวลึก ~26 [สมมติ วัดของจริง]
#   ติดผนังท้ายของฝาหลัง กลางหุ่น x 110-140, z 69-91 (ใต้มุมลบ z 98, ห่างฝาพัดลม x ≤ 86) กดถึงจากท้ายเหมือนปุ่มฉุกเฉิน
#   ตัวสวิตช์เติมรูเต็ม → ไม่มีช่องให้เห็นข้างใน (กฎ Joo); ผนัง 2.4 อยู่ในช่วงความหนาแผงของสวิตช์กดล็อกทั่วไป [สมมติ]
# ฟิวส์: กระบอกฟิวส์ใบมีด (ATO/ATC) แบบสายพ่วง ~40 x 20 x 12 [สมมติ] วางในรางบน Deck_Rear x 96-140, y 216-236.4
#   ใต้ตัว KCD4 (KCD4 อยู่ z ≥ 69, รางสูงถึง z 55) ติดกับช่อง W2 (x 140-170) สายแบตขึ้นมาเข้าฟิวส์ได้สั้นที่สุด
#   ยึดด้วยเทปกาวสองหน้า/ตีนตุ๊กแกในราง (ไม่เจาะช่องสายรัดเพราะใต้ชั้นตรงนี้คือแบต ห่างแค่ 5 mm)
import traceback
import adsk.core
import adsk.fusion

SW = (110.0, 140.0, 69.0, 91.0)          # รู KCD4 x0 x1 z0 z1
WALL_IN, WALL_OUT = 242.6, 245.0
RAIL_X0, RAIL_X1, RAIL_Y0, RAIL_GAP, RAIL_T, RAIL_H = 96.0, 140.0, 214.0, 20.4, 2.0, 6.0
DECK_TOP = 49.0
TAG = 'fuse_switch_v1'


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

        def find_body(name):
            for occ in root.allOccurrences:
                bb = occ.component.bRepBodies.itemByName(name)
                if bb:
                    return occ.component, bb
            raise RuntimeError('ไม่พบ ' + name)

        def combine(c, b, solids, op, label):
            bf = c.features.baseFeatures.add()
            bf.startEdit()
            try:
                for i, s in enumerate(solids):
                    c.bRepBodies.add(s, bf).name = '%s tool %d' % (label, i)
            finally:
                bf.finishEdit()
            col = adsk.core.ObjectCollection.create()
            for i in range(len(solids)):
                col.add(c.bRepBodies.itemByName('%s tool %d' % (label, i)))
            ci = c.features.combineFeatures.createInput(b, col)
            ci.operation = op
            c.features.combineFeatures.add(ci)

        cc, cb = find_body('Cover_Rear')
        if cc.attributes.itemByName('autoDrommate', TAG) is None:
            v0 = cb.volume
            combine(cc, cb, [box(SW[0], WALL_IN - 1.0, SW[2], SW[1], WALL_OUT + 1.0, SW[3])], FO.CutFeatureOperation, 'kcd4 hole')
            cc.attributes.add('autoDrommate', TAG, '1')
            msg.append('Cover_Rear: รู KCD4 30x22 เนื้อลด %.0f mm3, bodies %d' % ((v0 - cc.bRepBodies.itemByName('Cover_Rear').volume) * 1000.0, cc.bRepBodies.count))
        else:
            msg.append('Cover_Rear: ทำไปแล้ว (ข้าม)')

        dc, db = find_body('Deck_Rear')
        if dc.attributes.itemByName('autoDrommate', TAG) is None:
            v0 = db.volume
            y_in0 = RAIL_Y0 + RAIL_T
            y_in1 = y_in0 + RAIL_GAP
            rails = [box(RAIL_X0, RAIL_Y0, DECK_TOP - 0.5, RAIL_X1, y_in0, DECK_TOP + RAIL_H),
                     box(RAIL_X0, y_in1, DECK_TOP - 0.5, RAIL_X1, y_in1 + RAIL_T, DECK_TOP + RAIL_H),
                     box(RAIL_X0 - RAIL_T, RAIL_Y0, DECK_TOP - 0.5, RAIL_X0, y_in1 + RAIL_T, DECK_TOP + RAIL_H)]   # ปลายปิดด้านซ้าย (ด้าน W2 เปิดให้สายเข้า)
            combine(dc, db, rails, FO.JoinFeatureOperation, 'fuse rails')
            dc.attributes.add('autoDrommate', TAG, '1')
            msg.append('Deck_Rear: รางฟิวส์ เนื้อเพิ่ม %.0f mm3, bodies %d' % ((dc.bRepBodies.itemByName('Deck_Rear').volume - v0) * 1000.0, dc.bRepBodies.count))
        else:
            msg.append('Deck_Rear: ทำไปแล้ว (ข้าม)')

        # ชิ้นจำลอง (ของซื้อ, สีส้ม)
        name = 'Power parts (dummy) v1'
        for occ in list(root.occurrences):
            if occ.component.name == name:
                occ.deleteMe()
        occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        c = occ.component
        c.name = name
        y_in0 = RAIL_Y0 + RAIL_T
        parts = [('KCD4 bezel 34x26 [assumed]', box(108.0, WALL_OUT, 67.0, 142.0, WALL_OUT + 2.0, 93.0)),
                 ('KCD4 body 30x22x26 [assumed]', box(SW[0] + 0.2, WALL_OUT - 26.0, SW[2] + 0.2, SW[1] - 0.2, WALL_OUT, SW[3] - 0.2)),
                 ('Fuse holder ATO 40x20x12 [assumed]', box(RAIL_X0 + 1.0, y_in0 + 0.2, DECK_TOP, RAIL_X0 + 41.0, y_in0 + 20.2, DECK_TOP + 12.0))]
        bf = c.features.baseFeatures.add()
        bf.startEdit()
        try:
            for (n, s) in parts:
                c.bRepBodies.add(s, bf).name = n
        finally:
            bf.finishEdit()
        msg.append('ชิ้นจำลอง: KCD4 + กระบอกฟิวส์')
        globals()['LAST_MSG'] = '\n'.join(msg)
        if not globals().get('BRIDGE'):
            ui.messageBox('\n'.join(msg))
    except Exception:
        if globals().get('BRIDGE'):
            raise
        if ui:
            ui.messageBox('ผิดพลาด:\n{}'.format(traceback.format_exc()))
