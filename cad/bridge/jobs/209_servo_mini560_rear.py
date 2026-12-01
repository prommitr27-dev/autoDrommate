# งาน 209 (2026-12-01, Joo "หมายถึงจากXLเป็นmini" / "ใช่" + "ทำต่อได้โดยไม่ต้องถามซ้ำ"): ไฟเซอร์โว 5 V = MINI560
# ต่อจากงาน 204: 1) ตัดเสา XL4015 #2 ชั้นหลัง 4 ต้น + อุดรู (2 รูหน้า y 125 ทะลุ Deck_Front ที่ซ้อนใต้ z 50–52)
# 2) รางสวม MINI560 33x18 + ช่องสายรัดบน Deck_Rear (แบบเดียวกับ MINI560 Pi)  3) ชิ้นจำลอง: ลบ XL4015 #2 ใส่ MINI560 เซอร์โว
# เลือกตำแหน่งแรกในรายการที่พื้นเต็มและไม่ทับอะไร (รวมใต้ชั้น 2 mm ตรงสายรัด) · ชน > 1 mm3 = ย้อน ไม่ save
import traceback
TAG = 'servo_mini560_rear'
NEED = 'esp32_turn_180_hw777'
DECK_Z, DECK_TOP = 50.0, 54.0
RAIL_T, RAIL_H, CLR = 2.0, 3.0, 0.2
POST_D, POST_H, CSK_D = 7.0, 5.0, 6.5
OLD = [(132.0, 125.0), (193.0, 125.0), (132.0, 156.0), (193.0, 156.0)]   # งาน 190
LAP_Y = 136.0
MW, MH = 33.0, 18.0
CAND = [(146.0, 145.0), (140.0, 145.0), (152.0, 145.0), (146.0, 143.0), (146.0, 148.0), (138.0, 143.0), (156.0, 148.0)]
design = adsk.fusion.Design.cast(app.activeProduct)
if design is None:
    raise RuntimeError('ไม่ใช่แบบหุ่น')
root = design.rootComponent
tl = design.timeline
tbm = adsk.fusion.TemporaryBRepManager.get()
FO = adsk.fusion.FeatureOperations
UNI = adsk.fusion.BooleanTypes.UnionBooleanType
DIF = adsk.fusion.BooleanTypes.DifferenceBooleanType
INT = adsk.fusion.BooleanTypes.IntersectionBooleanType
M = lambda x, y, z: adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)
V = adsk.core.Vector3D.create


def box(x0, y0, z0, x1, y1, z1):
    return tbm.createBox(adsk.core.OrientedBoundingBox3D.create(M((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), V(1, 0, 0), V(0, 1, 0),
                                                                abs(x1 - x0) / 10.0, abs(y1 - y0) / 10.0, abs(z1 - z0) / 10.0))


def cyl(x, y, z0, z1, d):
    return tbm.createCylinderOrCone(M(x, y, z0), d / 20.0, M(x, y, z1), d / 20.0)


def union(lst):
    s = lst[0]
    for t in lst[1:]:
        tbm.booleanOperation(s, t, UNI)
    return s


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


def rails_and_slots(x0, y0, L, W):
    il, iw = L + 2 * CLR, W + 2 * CLR
    xa, xb, ya, yb_ = x0, x0 + il, y0, y0 + iw
    xm = (xa + xb) / 2
    rails = [box(xa, ya - RAIL_T, DECK_TOP - 0.3, xb, ya, DECK_TOP + RAIL_H), box(xa, yb_, DECK_TOP - 0.3, xb, yb_ + RAIL_T, DECK_TOP + RAIL_H)]
    slots = [box(xm - 2.5, ya - RAIL_T - 0.25, DECK_Z - 1, xm + 2.5, ya + 0.25, DECK_TOP + RAIL_H + 1),
             box(xm - 2.5, yb_ - 0.25, DECK_Z - 1, xm + 2.5, yb_ + RAIL_T + 0.25, DECK_TOP + RAIL_H + 1)]
    return rails, slots, (xa + CLR, ya + CLR, xb - CLR, yb_ - CLR)


def clashes(t, skip):
    out = []
    for o in root.allOccurrences:
        for j in range(o.bRepBodies.count):
            ob = o.bRepBodies.item(j)
            if not ob.isSolid or not t.boundingBox.intersects(ob.boundingBox) or skip(o, ob):
                continue
            t2 = tbm.copy(t)
            tbm.booleanOperation(t2, tbm.copy(ob), INT)
            v = t2.volume * 1000
            if v > 1.0:
                out.append('%s/%s: %.1f mm3 %s' % (o.component.name[:30], ob.name[:50], v, rng(t2.boundingBox)))
    return out


def vol_in(t, b):
    v = tbm.copy(t)
    tbm.booleanOperation(v, tbm.copy(b), INT)
    return v.volume * 1000


ok = False
if design.attributes.itemByName('autoDrommate', TAG):
    print('ทำไปแล้ว (ข้าม)')
elif not design.attributes.itemByName('autoDrommate', NEED):
    print('ไม่พบงาน 204 ในแบบนี้ ไม่แก้')
else:
    start = tl.markerPosition
    try:
        print('version', app.activeDocument.dataFile.versionNumber, 'timeline', start, '/', tl.count)
        fc, fb = find_body('Deck_Front')
        rc, rb = find_body('Deck_Rear')
        mocc = [o for o in root.occurrences if o.component.name.startswith('Upper deck boards v5b')]
        if len(mocc) != 1:
            raise RuntimeError('ต้องเจอ Upper deck boards v5b 1 ชิ้น เจอ %d' % len(mocc))
        mc = mocc[0].component
        old_x2 = [mc.bRepBodies.item(i) for i in range(mc.bRepBodies.count) if mc.bRepBodies.item(i).name.startswith('XL4015 #2')]
        if len(old_x2) != 4:
            raise RuntimeError('ต้องเจอ XL4015 #2 4 ชิ้น เจอ %d' % len(old_x2))
        # ---- ตรวจก่อนแก้: เสาเดิมอยู่จริง ----
        for (x, y) in OLD:
            p = vol_in(cyl(x, y, DECK_TOP, DECK_TOP + POST_H, POST_D), rb)
            if not (130.0 < p < 150.0):    # (7^2-3.6^2)*pi/4*5 = 141.5
                raise RuntimeError('เสาเดิม (%.0f,%.0f) ไม่ตามคาด %.1f mm3' % (x, y, p))
        f0, r0 = fb.volume * 1000, rb.volume * 1000
        # ---- 1) ตัดเสา + อุดรู ----
        combine(rc, 'Deck_Rear', union([cyl(x, y, DECK_TOP, DECK_TOP + POST_H + 1.0, POST_D + 0.4) for (x, y) in OLD]), FO.CutFeatureOperation, 'xl4015 #2 posts removed')
        sgl = [p for p in OLD if p[1] >= LAP_Y]
        dbl = [p for p in OLD if p[1] < LAP_Y]
        combine(rc, 'Deck_Rear', union([cyl(x, y, DECK_Z, DECK_TOP, CSK_D + 0.2) for (x, y) in sgl] + [cyl(x, y, DECK_Z + 2.0, DECK_TOP, CSK_D + 0.2) for (x, y) in dbl]),
                FO.JoinFeatureOperation, 'xl4015 #2 holes fill rear')
        combine(fc, 'Deck_Front', union([cyl(x, y, DECK_Z, DECK_Z + 2.0, CSK_D + 0.2) for (x, y) in dbl]), FO.JoinFeatureOperation, 'xl4015 #2 holes fill front lap')
        fb, rb = fc.bRepBodies.itemByName('Deck_Front'), rc.bRepBodies.itemByName('Deck_Rear')
        want = 3.14159 * 9 * 3.8
        for (x, y) in OLD:
            full = vol_in(cyl(x, y, DECK_Z + 0.1, DECK_TOP - 0.1, 6.0), rb) + vol_in(cyl(x, y, DECK_Z + 0.1, DECK_TOP - 0.1, 6.0), fb)
            print('อุดรู (%.0f,%.0f): เนื้อ %.1f จาก %.1f mm3' % (x, y, full, want))
            if full < want - 8.0:
                raise RuntimeError('อุดรูไม่เต็ม')
        # ---- 2) เลือกตำแหน่งราง ----
        def skip_pre(o, ob):
            return ob.name.startswith('XL4015 #2')
        pick = None
        for (x0, y0) in CAND:
            r, s, mb = rails_and_slots(x0, y0, MW, MH)
            foot = box(mb[0] - 1, mb[1] - 4, DECK_Z, mb[2] + 1, mb[3] + 4, DECK_TOP)
            miss = foot.volume * 1000 - vol_in(foot, rb)
            xm = (mb[0] + mb[2]) / 2
            msg = []
            for nm, t in (('บนชั้น', box(mb[0] - 0.2, mb[1] - 2.2, DECK_TOP + 0.05, mb[2] + 0.2, mb[3] + 2.2, DECK_TOP + 6.0)),
                          ('ที่บัดกรีสายซ้าย', box(mb[0] - 10, mb[1] + 2, DECK_TOP + 0.5, mb[0], mb[3] - 2, DECK_TOP + 10)),
                          ('ที่บัดกรีสายขวา', box(mb[2], mb[1] + 2, DECK_TOP + 0.5, mb[2] + 10, mb[3] - 2, DECK_TOP + 10)),
                          ('ใต้ชั้นตรงสายรัด', box(xm - 2.5, mb[1] - 2.5, DECK_Z - 2.0, xm + 2.5, mb[3] + 2.5, DECK_Z - 0.05))):
                c = clashes(t, skip_pre)
                if c:
                    msg.append('%s: %s' % (nm, c))
            print('ตำแหน่ง (%.0f,%.0f) พื้นขาด %.1f mm3 %s' % (x0, y0, miss, msg))
            if miss < 2.0 and not msg:
                pick = (x0, y0)
                break
        if pick is None:
            raise RuntimeError('ไม่มีตำแหน่งราง MINI560 ที่ว่าง')
        r, s, mb = rails_and_slots(pick[0], pick[1], MW, MH)
        rails = union(r)
        rails_chk = tbm.copy(rails)
        combine(rc, 'Deck_Rear', rails, FO.JoinFeatureOperation, 'mini560 servo rails')
        combine(rc, 'Deck_Rear', union(s), FO.CutFeatureOperation, 'mini560 servo tie slots')
        # ---- 3) ชิ้นจำลอง ----
        for b in old_x2:
            mc.features.removeFeatures.add(b)
        nm = 'MINI560 buck (5V servo) 33x18 [datasheet drawing]'
        dum = box(mb[0], mb[1], DECK_TOP, mb[2], mb[3], DECK_TOP + 5.4)
        bf = mc.features.baseFeatures.add()
        bf.startEdit()
        try:
            mc.bRepBodies.add(tbm.copy(dum), bf).name = nm
        finally:
            bf.finishEdit()
        sap = design.appearances.itemByName('AD stand-in (not a made part)')
        for i in range(bf.bodies.count):
            if sap:
                bf.bodies.item(i).appearance = sap
        hard = ['MINI560 x ' + c for c in clashes(dum, lambda o, ob: ob.name.startswith('MINI560 buck (5V servo)'))]
        hard += ['ราง x ' + c for c in clashes(rails_chk, lambda o, ob: ob.name == 'Deck_Rear')]
        print('ชน: %s' % (hard if hard else 'ไม่มี'))
        if hard:
            raise RuntimeError('ชน: ย้อนกลับ ไม่ save')
        mc.name = 'Upper deck boards v5d (dummy: XL4015, MINI560 x2, Mini360)'
        for i in range(mc.bRepBodies.count):
            k = mc.bRepBodies.item(i)
            if k.name.startswith('XL4015 #1'):
                k.name = k.name.replace('XL4015 #1', 'XL4015')
            print('  %-75s %s' % (k.name[:75], rng(k.boundingBox)))
        fb, rb = fc.bRepBodies.itemByName('Deck_Front'), rc.bRepBodies.itemByName('Deck_Rear')
        print('Deck_Front %.1f -> %.1f | Deck_Rear %.1f -> %.1f mm3, lumps %d %d' % (f0, fb.volume * 1000, r0, rb.volume * 1000, fb.lumps.count, rb.lumps.count))
        design.attributes.add('autoDrommate', TAG, '1')
        app.activeDocument.save('autoDrommate: servo 5V rail = MINI560 on Deck_Rear, XL4015 #2 posts removed and holes filled (209)')
        print('saved, MINI560 servo at', pick)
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
    HIDE = ('Cover_Front', 'Cover_Rear', 'Old PanTilt', 'Cover parts', 'Face_Plate', 'Eye_', 'Front_Grille', 'Fan_Cover', 'Stripe_', 'Fender_',
            'Front_Bumper', 'PanTilt_Shroud', 'Top_Handle', 'Camera_Window_Cap', 'Cover_Post')
    hidden = []
    for o in root.occurrences:
        if any(o.component.name.startswith(k) for k in HIDE) and o.isLightBulbOn:
            o.isLightBulbOn = False
            hidden.append(o)
    vp = app.activeViewport
    try:
        for tag, tgt, eye, up in (('top', (125, 125, 60), (125, 125, 420), (0, 1, 0)), ('iso_rear', (150, 150, 62), (300, 330, 230), (0, 0, 1))):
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
