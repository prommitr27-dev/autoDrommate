# งาน 229 (2026-12-04): แก้แบบให้ตรงกับน็อตที่สั่งจริง (ตะกร้า Shopee ฿1,438, ตรวจใน job 228) — Joo สั่ง "แพลนแก้แบบให้ตรงกับของ แล้วแก้เลย"
# 1) รอยต่อชั้นบนหน้า/หลัง คู่ x 200 (y 124 / 136) อยู่ใต้โมดูล MOSFET แปรง (x 184.2–201.2 y 126.2–160.2)
#    → อุดรูเดิม แล้วเจาะใหม่ที่ x ถัดไปทางขวาที่ว่าง (ลอง 210, 212, 208, 214) ใช้ M3x10 หัวจม + แหวน + ไนล่อน (หัวบน, น็อตล่าง)
# 2) ครอบล้อ Fender_L/R: ของจริงเป็น M3x14 หัวจม (socket ISO 4762, หัว Ø5.5 สูง 3) แทนหัวกลม
#    → คว้านบ่า Ø6.5 ลึก 3.2 ที่ผิวนอก 4 รู ให้หัวจมเสมอผิว, เปลี่ยน dummy
# 3) ESP32 บอร์ดขยาย: สกรูใต้ชั้นบนเปลี่ยน M3x6 → M3x8 หัวกลม (กินเกลียวเสา 4 mm) → เปลี่ยน dummy
# ชน = ย้อน timeline ไม่ save
import traceback
TAG = 'fasteners_match_cart_229'
NEED = 'power_board_rear_screws'
DECK_Z, LAP, DECK_TOP = 50.0, 52.0, 54.0
M3 = 3.2
OLD_X, ROWS = 200.0, (124.0, 136.0)
CAND_X = (210.0, 212.0, 208.0, 214.0)
FENDER = {'L': (18.0, 26.0, +1), 'R': (232.0, 224.0, -1)}   # ผิวนอก, ผิวใน, ทิศเข้าใน
FY, FZ, CB_D, CB_DEP = (100.0, 122.0), 74.0, 6.5, 3.2

design = adsk.fusion.Design.cast(app.activeProduct)
root = design.rootComponent
tl = design.timeline
tbm = adsk.fusion.TemporaryBRepManager.get()
FO = adsk.fusion.FeatureOperations
UNI = adsk.fusion.BooleanTypes.UnionBooleanType
INT = adsk.fusion.BooleanTypes.IntersectionBooleanType
M = lambda x, y, z: adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)
V = adsk.core.Vector3D.create


def cyl(x, y, z0, z1, d):
    return tbm.createCylinderOrCone(M(x, y, z0), d / 20.0, M(x, y, z1), d / 20.0)


def xcyl(x0, x1, y, z, d):
    return tbm.createCylinderOrCone(M(x0, y, z), d / 20.0, M(x1, y, z), d / 20.0)


def rng(bb):
    return 'x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (bb.minPoint.x * 10, bb.maxPoint.x * 10, -bb.maxPoint.y * 10, -bb.minPoint.y * 10, bb.minPoint.z * 10, bb.maxPoint.z * 10)


def find_body(name):
    for o in root.allOccurrences:
        b = o.component.bRepBodies.itemByName(name)
        if b:
            if not o.transform2.isEqualTo(adsk.core.Matrix3D.create()):
                raise RuntimeError('transform ไม่ใช่ identity: ' + o.fullPathName)
            return o.component, b
    raise RuntimeError('ไม่พบ ' + name)


def find_comp(prefix):
    for o in root.allOccurrences:
        if o.component.name.startswith(prefix):
            if not o.transform2.isEqualTo(adsk.core.Matrix3D.create()):
                raise RuntimeError('transform ไม่ใช่ identity: ' + o.fullPathName)
            return o.component
    raise RuntimeError('ไม่พบ component ' + prefix)


def combine(c, bname, solid, op, label):
    b = c.bRepBodies.itemByName(bname)
    bf = c.features.baseFeatures.add()
    bf.startEdit()
    try:
        c.bRepBodies.add(solid, bf).name = label
    finally:
        bf.finishEdit()
    col = adsk.core.ObjectCollection.create()
    for i in range(bf.bodies.count):
        col.add(bf.bodies.item(i))
    ci = c.features.combineFeatures.createInput(b, col)
    ci.operation = op
    c.features.combineFeatures.add(ci)


def vol_in(t, b):
    v = tbm.copy(t)
    tbm.booleanOperation(v, tbm.copy(b), INT)
    return v.volume * 1000


def clashes(t, skip):
    hard, soft = [], []
    for o in root.allOccurrences:
        for j in range(o.bRepBodies.count):
            ob = o.bRepBodies.item(j)
            if not ob.isSolid or not t.boundingBox.intersects(ob.boundingBox) or skip(o, ob):
                continue
            t2 = tbm.copy(t)
            tbm.booleanOperation(t2, tbm.copy(ob), INT)
            v = t2.volume * 1000
            if v > 0.5:
                s = '%s/%s: %.1f mm3 %s' % (o.component.name[:30], ob.name[:50], v, rng(t2.boundingBox))
                (soft if o.component.name.startswith('Wiring') else hard).append(s)
    return hard, soft


def add_dummies(c, lst):
    bf = c.features.baseFeatures.add()
    bf.startEdit()
    try:
        for nm, t in lst:
            c.bRepBodies.add(tbm.copy(t), bf).name = nm
    finally:
        bf.finishEdit()
    sap = design.appearances.itemByName('AD stand-in (not a made part)')
    for i in range(bf.bodies.count):
        if sap:
            bf.bodies.item(i).appearance = sap


def deck_joint_parts(x, y):
    # หัวจม ISO 4762 Ø5.5 สูง 3 บน / แหวน Ø7 x0.5 + ไนล่อน AF5.5 สูง 4 (กลม Ø6.4) ล่าง / ก้าน Ø3 ยาว 10
    return [('M3x10 socket head [ISO 4762] deck joint @(%.0f,%.0f)' % (x, y), cyl(x, y, DECK_TOP, DECK_TOP + 3.0, 5.5)),
            ('M3x10 shank D3 deck joint @(%.0f,%.0f)' % (x, y), cyl(x, y, DECK_TOP - 10.0, DECK_TOP, 3.0)),
            ('M3 washer D7x0.5 deck joint @(%.0f,%.0f)' % (x, y), cyl(x, y, DECK_Z - 0.5, DECK_Z, 7.0)),
            ('M3 nyloc nut [DIN 985, round approx] deck joint @(%.0f,%.0f)' % (x, y), cyl(x, y, DECK_Z - 4.5, DECK_Z - 0.5, 6.4))]


ok = False
if design.attributes.itemByName('autoDrommate', TAG):
    print('ทำไปแล้ว (ข้าม)')
elif not design.attributes.itemByName('autoDrommate', NEED):
    print('ไม่พบงาน 220 ในแบบนี้ ไม่แก้')
else:
    start = tl.markerPosition
    try:
        print('version', app.activeDocument.dataFile.versionNumber, 'timeline', start, '/', tl.count)
        fc, fb = find_body('Deck_Front')
        rc, rb = find_body('Deck_Rear')
        f0, r0 = fb.volume * 1000, rb.volume * 1000
        # ---------- 1) ย้ายรอยต่อชั้นบน x200
        for y in ROWS:
            a, b = vol_in(cyl(OLD_X, y, DECK_Z, LAP, 2.9), fb), vol_in(cyl(OLD_X, y, LAP, DECK_TOP, 2.9), rb)
            print('รูเดิม (%.0f,%.0f): เนื้อในรู Deck_Front %.2f Deck_Rear %.2f mm3 (ควร ~0 = มีรู)' % (OLD_X, y, a, b))
            if a > 1 or b > 1:
                raise RuntimeError('ไม่พบรูเดิมที่ (%.0f,%.0f)' % (OLD_X, y))
        mfc = find_comp('Upper deck boards v5e')

        def skip_deck(o, ob):
            return ob.name in ('Deck_Front', 'Deck_Rear') or 'deck joint @' in ob.name
        full = 3.14159 * 3.5 * 3.5 * 2
        pick = None
        for x in CAND_X:
            msgs = []
            for y in ROWS:
                a, b = vol_in(cyl(x, y, DECK_Z, LAP, 7.0), fb), vol_in(cyl(x, y, LAP, DECK_TOP, 7.0), rb)
                if abs(a - full) > 1.5 or abs(b - full) > 1.5:
                    msgs.append('ชั้นซ้อนไม่เต็มที่ y%.0f (%.1f/%.1f จาก %.1f)' % (y, a, b, full))
                    continue
                for nm, t in deck_joint_parts(x, y):
                    h, s = clashes(t, skip_deck)
                    msgs += ['%s x %s' % (nm[:28], c) for c in h]
                    if s:
                        print('  x%.0f y%.0f %s ชนสาย (ย้ายสายได้): %s' % (x, y, nm[:28], s))
            print('x %.0f: %s' % (x, msgs if msgs else 'ว่าง'))
            if not msgs:
                pick = x
                break
        if pick is None:
            raise RuntimeError('ไม่มีตำแหน่งว่างสำหรับรอยต่อ x200')
        for y in ROWS:
            combine(fc, 'Deck_Front', cyl(OLD_X, y, DECK_Z, LAP, M3 + 0.4), FO.JoinFeatureOperation, 'deck joint hole fill (%.0f,%.0f) F' % (OLD_X, y))
            combine(rc, 'Deck_Rear', cyl(OLD_X, y, LAP, DECK_TOP, M3 + 0.4), FO.JoinFeatureOperation, 'deck joint hole fill (%.0f,%.0f) R' % (OLD_X, y))
            combine(fc, 'Deck_Front', cyl(pick, y, DECK_Z - 1, LAP + 0.01, M3), FO.CutFeatureOperation, 'deck joint hole (%.0f,%.0f) F' % (pick, y))
            combine(rc, 'Deck_Rear', cyl(pick, y, LAP - 0.01, DECK_TOP + 1, M3), FO.CutFeatureOperation, 'deck joint hole (%.0f,%.0f) R' % (pick, y))
        dl = []
        for y in ROWS:
            dl += deck_joint_parts(pick, y)
        add_dummies(mfc, dl)
        fb, rb = fc.bRepBodies.itemByName('Deck_Front'), rc.bRepBodies.itemByName('Deck_Rear')
        print('Deck_Front %.1f -> %.1f, Deck_Rear %.1f -> %.1f mm3, lumps %d/%d' % (f0, fb.volume * 1000, r0, rb.volume * 1000, fb.lumps.count, rb.lumps.count))
        for y in ROWS:
            print('  รูใหม่ (%.0f,%.0f) เนื้อในรู %.2f / %.2f, รูเดิมอุดแล้ว %.2f / %.2f' % (
                pick, y, vol_in(cyl(pick, y, DECK_Z, LAP, 2.9), fb), vol_in(cyl(pick, y, LAP, DECK_TOP, 2.9), rb),
                vol_in(cyl(OLD_X, y, DECK_Z, LAP, 3.0), fb), vol_in(cyl(OLD_X, y, LAP, DECK_TOP, 3.0), rb)))

        # ---------- 2) ครอบล้อ: บ่าคว้านหัวจม
        fmc = find_comp('Fender M3 fasteners')
        old = [fmc.bRepBodies.item(i) for i in range(fmc.bRepBodies.count)
               if ('button head bolt head' in fmc.bRepBodies.item(i).name or 'M3x14 bolt shank' in fmc.bRepBodies.item(i).name)]
        print('dummy ครอบล้อเดิม', len(old))
        if len(old) != 8:
            raise RuntimeError('dummy ครอบล้อเดิมต้อง 8 (หัว 4 + ก้าน 4)')
        fdl = []
        for side, (xo, xi, s) in FENDER.items():
            cname = 'Fender_' + side
            cc, cb = find_body(cname)
            c0 = cb.volume * 1000
            for y in FY:
                m = vol_in(xcyl(xo, xo + s * CB_DEP, y, FZ, CB_D), cb)
                want = 3.14159 * (CB_D / 2) ** 2 * CB_DEP - 3.14159 * (M3 / 2) ** 2 * CB_DEP
                print('%s y%.0f เนื้อที่จะคว้าน %.1f / ~%.1f mm3' % (cname, y, m, want))
                if m < want * 0.9:
                    raise RuntimeError('%s y%.0f ผิวนอกไม่ตรงที่คาด' % (cname, y))
                combine(cc, cname, xcyl(xo - s * 1.0, xo + s * CB_DEP, y, FZ, CB_D), FO.CutFeatureOperation, 'socket head counterbore %s y%.0f' % (side, y))
                hx = xo + s * CB_DEP
                fdl += [('M3x14 socket head [ISO 4762] D5.5x3 fender %s y%.0f' % (side, y), xcyl(hx - s * 3.0, hx, y, FZ, 5.5)),
                        ('M3x14 bolt shank D3 fender %s y%.0f' % (side, y), xcyl(hx, hx + s * 14.0, y, FZ, 3.0))]
            print('%s %.1f -> %.1f mm3' % (cname, c0, cc.bRepBodies.itemByName(cname).volume * 1000))
        for b in old:
            fmc.features.removeFeatures.add(b)
        add_dummies(fmc, fdl)

        def skip_f(o, ob):
            return o.component == fmc or ob.name.startswith('Fender_') or ob.name == 'Cover_Front'
        hard = []
        for nm, t in fdl:
            h, s = clashes(t, skip_f)
            hard += ['%s x %s' % (nm[:40], c) for c in h]
        for nm, t in dl:
            h, s = clashes(t, skip_deck)
            hard += ['%s x %s' % (nm[:40], c) for c in h]
        print('ชน: %s' % (hard if hard else 'ไม่มี'))
        if hard:
            raise RuntimeError('ชน: ย้อนกลับ ไม่ save')

        # ---------- 3) ESP32 สกรูใต้ชั้นบน
        n = 0
        for o in root.allOccurrences:
            for j in range(o.component.bRepBodies.count):
                b = o.component.bRepBodies.item(j)
                if b.name.startswith('M3x6 pan head under de'):
                    b.name = b.name.replace('M3x6 pan head', 'M3x8 button head (thread 4 into standoff)', 1)
                    n += 1
        print('เปลี่ยนชื่อ dummy ESP32', n)

        design.attributes.add('autoDrommate', TAG, '%.0f' % pick)
        app.activeDocument.save('autoDrommate: fasteners match bought parts - deck joint x200 -> x%.0f clear of MOSFET, fender socket counterbores, ESP32 M3x8 (229)' % pick)
        print('saved, version', app.activeDocument.dataFile.versionNumber)
        ok = True
    except Exception:
        print(traceback.format_exc())
        try:
            if tl.markerPosition > start:
                tl.markerPosition = start
                tl.deleteAllAfterMarker()
                print('[ย้อน timeline กลับ %d แล้ว ไม่ save]' % start)
        except Exception:
            print('[ย้อนไม่สำเร็จ] ' + traceback.format_exc().splitlines()[-1])
if ok:
    HIDE = ('Cover_Front', 'Cover_Rear', 'Old PanTilt', 'Cover parts', 'Face_Plate', 'Eye_', 'Front_Grille', 'Fan_Cover', 'Stripe_',
            'Front_Bumper', 'PanTilt_Shroud', 'Top_Handle', 'Camera_Window_Cap', 'Cover_Post')
    hidden = []
    for o in root.occurrences:
        if any(o.component.name.startswith(k) for k in HIDE) and o.isLightBulbOn:
            o.isLightBulbOn = False
            hidden.append(o)
    vp = app.activeViewport
    try:
        for tag, tgt, eye, up in (('deck', (200, 135, 55), (300, 60, 200), (0, 0, 1)), ('fender', (125, 111, 74), (-150, 60, 160), (0, 0, 1))):
            cam = vp.camera
            cam.target = M(*tgt)
            cam.eye = M(*eye)
            cam.upVector = V(*up)
            cam.isFitView = False
            vp.camera = cam
            vp.refresh()
            adsk.doEvents()
            vp.saveAsImageFile(RESULT_PREFIX + '_%s.png' % tag, 1600, 1000)
    finally:
        for o in hidden:
            o.isLightBulbOn = True
