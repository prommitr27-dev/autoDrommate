# งาน 137 (2026-11-26): เปลี่ยนแผงเซอร์โว (แผ่นปรุจำลอง) เป็นบอร์ด PCA9685 พร้อมเสายึด (Joo: "ระยะรูของบอร์ด PCA9685 ไปเอาจาก datasheet")
# ขนาดบอร์ดจากไฟล์ PCB ของ Adafruit 815 rev C (github.com/adafruit/Adafruit-16-Channel-PWM-Servo-Driver-PCB) [สเปก]:
#   บอร์ด 62.23 x 25.4, รู 4 มุม Ø2.5 ห่าง 55.88 x 19.05 (ศูนย์รูห่างขอบสั้น 3.175, ขอบยาว 3.175); ขาเซอร์โว 3x4 x4 ชุดตามขอบยาวหนึ่ง, ขั้วสกรู 3.5 mm ขอบยาวอีกข้าง
#   บอร์ดจีนทรงเดียวกันส่วนมากใช้ขนาดนี้ [สมมติ ต้องเทียบกับบอร์ดจริงของ Joo]
# วาง: แกนยาวตามแนว y ศูนย์ (125, 68) ที่เดิมของแผ่นปรุ ใต้รูร้อยสาย Pan-Tilt: บอร์ด x 112.3–137.7, y 36.9–99.1
#   ขาเซอร์โวหันขวา (x 130–137.6), ขั้วสกรู V+ หันซ้าย (ใกล้ MINI560 เซอร์โว x 42–75)
# ยึด: เสาพิมพ์ Ø6 สูง 5 บน Deck_Front รูทะลุ Ø2.7 + หัวจม Ø5.2 ลึก 1.25 จากใต้ชั้น, M2.5x14 หัวจม + น็อตตัวเมียบนบอร์ด
#   (ชั้น 4 + เสา 5 + บอร์ด 1.6 + น็อต 2 = 12.6 ≤ 14) แบบเดียวกับที่ยึด IMU / MDD3A
# ตัดเสาแผ่นปรุเดิม 4 ต้น (Ø5 สูง 5 ที่ x 107/143, y 40/96) ออกจากผิวชั้น รูเดิม Ø2.2 ในชั้นปล่อยไว้ (ใช้ร้อยเคเบิลไทร์ได้)
import traceback
TAG = 'pca9685_mount_v1'
DECK_Z, DECK_TOP = 50.0, 54.0
POST_D, POST_H, HOLE_D, CSK_D, CSK_DEPTH = 6.0, 5.0, 2.7, 5.2, 1.25
CX, CY = 125.0, 68.0
def rx(yb): return CX - (yb - 6.223)       # พิกัดบอร์ด rev C → หุ่น
def ry(xb): return CY + (xb - 29.21)
HOLES = [(rx(yb), ry(xb)) for xb in (1.27, 57.15) for yb in (-3.302, 15.748)]
OLD = [(107.0, 40.0), (143.0, 40.0), (107.0, 96.0), (143.0, 96.0)]
design = adsk.fusion.Design.cast(app.activeProduct)
if design is None:
    raise RuntimeError('เอกสารที่เปิดอยู่ไม่ใช่แบบหุ่น (Design): ไม่ทำอะไร')
root = design.rootComponent
tbm = adsk.fusion.TemporaryBRepManager.get()
FO = adsk.fusion.FeatureOperations
UNI = adsk.fusion.BooleanTypes.UnionBooleanType
DIF = adsk.fusion.BooleanTypes.DifferenceBooleanType
def P(x, y, z): return adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)
def box(x0, y0, z0, x1, y1, z1):
    ctr = adsk.core.Point3D.create((x0 + x1) / 20.0, -(y0 + y1) / 20.0, (z0 + z1) / 20.0)
    return tbm.createBox(adsk.core.OrientedBoundingBox3D.create(ctr, adsk.core.Vector3D.create(1, 0, 0),
                         adsk.core.Vector3D.create(0, 1, 0), (x1 - x0) / 10.0, (y1 - y0) / 10.0, (z1 - z0) / 10.0))
def cyl(x, y, z0, z1, d): return tbm.createCylinderOrCone(P(x, y, z0), d / 20.0, P(x, y, z1), d / 20.0)
def cone(x, y, z0, z1, d0, d1): return tbm.createCylinderOrCone(P(x, y, z0), d0 / 20.0, P(x, y, z1), d1 / 20.0)
def union(lst):
    s = lst[0]
    for t in lst[1:]:
        tbm.booleanOperation(s, t, UNI)
    return s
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
try:
    c = None
    for occ in root.allOccurrences:
        if occ.component.bRepBodies.itemByName('Deck_Front'):
            c = occ.component
            break
    if c is None:
        raise RuntimeError('ไม่พบ Deck_Front')
    b = c.bRepBodies.itemByName('Deck_Front')
    bb = b.boundingBox
    print('Deck_Front z %.1f..%.1f (คาด 50..59)' % (bb.minPoint.z * 10, bb.maxPoint.z * 10))
    if abs(bb.minPoint.z * 10 - DECK_Z) > 0.2:
        raise RuntimeError('ระดับชั้นไม่ตรงที่คาด: ไม่แก้')
    print('รู PCA9685:', ['(%.2f, %.2f)' % h for h in HOLES])
    if c.attributes.itemByName('autoDrommate', TAG) is None:
        v0 = b.volume
        combine(c, b, union([cyl(x, y, DECK_TOP + 0.01, DECK_TOP + POST_H + 1.0, 5.6) for (x, y) in OLD]), FO.CutFeatureOperation, 'old hub posts cut')
        v1 = c.bRepBodies.itemByName('Deck_Front').volume
        combine(c, c.bRepBodies.itemByName('Deck_Front'), union([cyl(x, y, DECK_TOP - 0.5, DECK_TOP + POST_H, POST_D) for (x, y) in HOLES]), FO.JoinFeatureOperation, 'pca posts tool')
        hs = []
        for (x, y) in HOLES:
            h = cyl(x, y, DECK_Z - 1.0, DECK_TOP + POST_H + 1.0, HOLE_D)
            tbm.booleanOperation(h, cone(x, y, DECK_Z - 0.01, DECK_Z + CSK_DEPTH, CSK_D, HOLE_D), UNI)
            hs.append(h)
        combine(c, c.bRepBodies.itemByName('Deck_Front'), union(hs), FO.CutFeatureOperation, 'pca holes tool')
        c.attributes.add('autoDrommate', TAG, '1')
        v2 = c.bRepBodies.itemByName('Deck_Front').volume
        print('Deck_Front: ตัดเสาเดิม %+.0f mm3, เสา PCA9685 + รู %+.0f mm3, bodies %d' % ((v1 - v0) * 1000, (v2 - v1) * 1000, c.bRepBodies.count))
    else:
        print('Deck_Front: ทำไปแล้ว (ข้าม)')
    for occ in list(root.occurrences):
        nm = occ.component.name
        if nm in ('Servo hub (dummy) v1', 'PCA9685 servo driver (dummy, Adafruit 815 size)'):
            occ.deleteMe()
            print('ลบชิ้นจำลองเดิม:', nm)
    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    dc = occ.component
    dc.name = 'PCA9685 servo driver (dummy, Adafruit 815 size)'
    zb = DECK_TOP + POST_H
    board = box(rx(18.923), ry(-1.905), zb, rx(-6.477), ry(60.325), zb + 1.6)
    for (x, y) in HOLES:
        tbm.booleanOperation(board, cyl(x, y, zb - 1, zb + 3, 2.5), DIF)
    parts = [('PCA9685 board 62.23x25.4 [spec Adafruit 815]', board),
             ('PCA9685 servo headers 3x16 h8.5 [spec layout, height assumed]', box(rx(1.27), ry(3.81), zb + 1.6, rx(-6.35), ry(54.61), zb + 10.1)),
             ('PCA9685 V+ screw terminal 3.5mm 2-pin [assumed size]', box(rx(18.8), ry(25.7), zb + 1.6, rx(11.2), ry(32.7), zb + 10.1)),
             ('C1 1000uF D10x20 at V+ terminal [assumed]', cyl(rx(14.5), ry(14.0), zb + 1.6, zb + 21.6, 10.0)),
             ('servo plugs MG996R x2 on CH0/CH1 [assumed 15 high]', box(rx(1.27), ry(3.81), zb + 10.1, rx(-6.35), ry(9.0), zb + 25.0))]
    bf = dc.features.baseFeatures.add()
    bf.startEdit()
    try:
        for (n, s) in parts:
            dc.bRepBodies.add(s, bf).name = n
    finally:
        bf.finishEdit()
    ap = design.appearances.itemByName('AD stand-in (not a made part)')
    if ap:
        for i in range(dc.bRepBodies.count):
            dc.bRepBodies.item(i).appearance = ap
    print('ชิ้นจำลอง PCA9685: %d ชิ้น, สี stand-in %s' % (dc.bRepBodies.count, 'ใส่แล้ว' if ap else 'ไม่พบ'))
    for i in range(dc.bRepBodies.count):
        k = dc.bRepBodies.item(i).boundingBox
        print('  %-62s x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (dc.bRepBodies.item(i).name, k.minPoint.x * 10, k.maxPoint.x * 10, -k.maxPoint.y * 10, -k.minPoint.y * 10, k.minPoint.z * 10, k.maxPoint.z * 10))
    # ตรวจชนกับทุกชิ้น (รวมที่ซ่อน)
    hits = []
    for o in root.allOccurrences:
        if o.component == dc:
            continue
        for j in range(o.component.bRepBodies.count):
            ob = o.component.bRepBodies.item(j)
            for i in range(dc.bRepBodies.count):
                db = dc.bRepBodies.item(i)
                if not db.boundingBox.intersects(ob.boundingBox):
                    continue
                t1 = tbm.copy(db); t2 = tbm.copy(ob)
                try:
                    tbm.booleanOperation(t1, t2, adsk.fusion.BooleanTypes.IntersectionBooleanType)
                    if t1.volume * 1000 > 0.5:
                        hits.append('%s x %s: %.1f mm3' % (db.name, ob.name, t1.volume * 1000))
                except Exception:
                    pass
    print('ชน: %s' % (hits if hits else 'ไม่มี'))
    app.activeDocument.save('autoDrommate: PCA9685 mount from Adafruit 815 board file (137)')
    print('saved')
except Exception:
    print('[ERROR] ไม่ save\n' + traceback.format_exc())
    raise
vp = app.activeViewport
cam = vp.camera
cam.target = P(125, 68, 60)
cam.eye = P(60, -40, 160)
cam.upVector = adsk.core.Vector3D.create(0, 0, 1)
cam.isFitView = False
vp.camera = cam
vp.refresh()
adsk.doEvents()
vp.saveAsImageFile(RESULT_PREFIX + '_pca.png', 1600, 1000)
