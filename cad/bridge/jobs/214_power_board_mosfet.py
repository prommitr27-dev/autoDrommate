# งาน 214 (2026-12-01): ใส่ power board 50x30 และโมดูล MOSFET แปรง 34x17 ลงแบบ (Deck_Rear) ต่อจากงาน 209, ที่ว่างจากงาน 213
# power board: แผ่นปรุ 50x30 [แบบเดิม 22] เสา Ø7 สูง 5 x4 (2 รูทแยงมุม Ø3.2 หัวจม M3 จากใต้ชั้น + น็อตบน, 2 ต้นรองเฉย ๆ) ขั้วสกรูหันหน้า (-y)
# MOSFET: 34 x 17 x 12 [สเปก ผู้ขาย make.epfl Module_D4184] ยาวตาม y ในรางสวม + สายรัด (รุ่นจริงยังไม่ซื้อ)
# ชน > 1 mm3 = ย้อน ไม่ save
import traceback
TAG = 'power_board_mosfet_v1'
NEED = 'servo_mini560_rear'
DECK_Z, DECK_TOP = 50.0, 54.0
RAIL_T, RAIL_H, CLR = 2.0, 3.0, 0.2
POST_D, POST_H, M3, CSK_D, CSK_DEP = 7.0, 5.0, 3.2, 6.5, 1.8
PB = (155.0, 174.0, 50.0, 30.0)
QW, QL, QH, QY0 = 17.0, 34.0, 12.0, 126.0
QX = [187.0, 186.0, 185.0, 184.0, 183.0]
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


def rails_v(x0, y0, W, L):
    iw, il = W + 2 * CLR, L + 2 * CLR
    xa, xb, ya, yb_ = x0, x0 + iw, y0, y0 + il
    ym = (ya + yb_) / 2
    rails = [box(xa - RAIL_T, ya, DECK_TOP - 0.3, xa, yb_, DECK_TOP + RAIL_H), box(xb, ya, DECK_TOP - 0.3, xb + RAIL_T, yb_, DECK_TOP + RAIL_H)]
    slots = [box(xa - RAIL_T - 0.25, ym - 2.5, DECK_Z - 1, xa + 0.25, ym + 2.5, DECK_TOP + RAIL_H + 1),
             box(xb - 0.25, ym - 2.5, DECK_Z - 1, xb + RAIL_T + 0.25, ym + 2.5, DECK_TOP + RAIL_H + 1)]
    return rails, slots, (xa + CLR, ya + CLR, xb - CLR, yb_ - CLR)


ok = False
if design.attributes.itemByName('autoDrommate', TAG):
    print('ทำไปแล้ว (ข้าม)')
elif not design.attributes.itemByName('autoDrommate', NEED):
    print('ไม่พบงาน 209 ในแบบนี้ ไม่แก้')
else:
    start = tl.markerPosition
    try:
        print('version', app.activeDocument.dataFile.versionNumber, 'timeline', start, '/', tl.count)
        fc, fb = find_body('Deck_Front')
        rc, rb = find_body('Deck_Rear')
        mocc = [o for o in root.occurrences if o.component.name.startswith('Upper deck boards v5d')]
        if len(mocc) != 1:
            raise RuntimeError('ต้องเจอ Upper deck boards v5d 1 ชิ้น เจอ %d' % len(mocc))
        mc = mocc[0].component
        r0 = rb.volume * 1000

        def none(o, ob):
            return False
        # ---- MOSFET: เลือก x ----
        pick = None
        for qx in QX:
            r, s, q = rails_v(qx, QY0, QW, QL)
            msg = []
            for t, z0 in [(t, 53.0) for t in r] + [(t, 50.0) for t in s]:
                k = t.boundingBox
                f = box(k.minPoint.x * 10, -k.maxPoint.y * 10, z0, k.maxPoint.x * 10, -k.minPoint.y * 10, 54.0)
                miss = f.volume * 1000 - vol_in(f, rb)
                if miss > 0.5:
                    msg.append('พื้นขาด %.1f ที่ %s' % (miss, rng(k)))
            ym = (q[1] + q[3]) / 2
            for nm, t in (('บนชั้น', box(q[0] - 2.2, q[1], 54.05, q[2] + 2.2, q[3], 54.0 + QH)),
                          ('สายหน้า', box(q[0] + 1, q[1] - 8, 56.0, q[2] - 1, q[1], 66.0)),
                          ('สายหลัง', box(q[0] + 1, q[3], 54.5, q[2] - 1, q[3] + 6, 66.0)),
                          ('ใต้ชั้น', box(q[0] - 2.5, ym - 2.5, 48.0, q[2] + 2.5, ym + 2.5, 49.95))):
                c = clashes(t, none)
                if c:
                    msg.append('%s %s' % (nm, c))
            print('MOSFET x %.0f: %s' % (qx, msg if msg else 'ว่าง'))
            if not msg:
                pick = qx
                break
        if pick is None:
            raise RuntimeError('ไม่มีที่ MOSFET')
        # ---- power board ----
        px, py, pw, pd = PB
        hol = [(px + 4, py + 26), (px + 46, py + 4)]
        sup = [(px + 4, py + 4), (px + 46, py + 26)]
        for (x, y) in hol + sup:
            f = cyl(x, y, DECK_Z, DECK_TOP, 8.0)
            miss = f.volume * 1000 - vol_in(f, rb)
            if miss > 0.5:
                raise RuntimeError('พื้นไม่เต็มตรงเสา (%.0f,%.0f) ขาด %.1f' % (x, y, miss))
        posts = union([cyl(x, y, DECK_TOP - 0.3, DECK_TOP + POST_H, POST_D) for (x, y) in hol + sup])
        posts_chk = tbm.copy(posts)
        combine(rc, 'Deck_Rear', posts, FO.JoinFeatureOperation, 'power board posts')
        hs = []
        for (x, y) in hol:
            h = cyl(x, y, DECK_Z - 1, DECK_TOP + POST_H + 1, M3)
            tbm.booleanOperation(h, tbm.createCylinderOrCone(M(x, y, DECK_Z - 0.01), CSK_D / 20.0, M(x, y, DECK_Z + CSK_DEP), M3 / 20.0), UNI)
            hs.append(h)
        combine(rc, 'Deck_Rear', union(hs), FO.CutFeatureOperation, 'power board holes')
        r, s, q = rails_v(pick, QY0, QW, QL)
        rails = union(r)
        rails_chk = tbm.copy(rails)
        combine(rc, 'Deck_Rear', rails, FO.JoinFeatureOperation, 'mosfet rails')
        combine(rc, 'Deck_Rear', union(s), FO.CutFeatureOperation, 'mosfet tie slots')
        # ---- ชิ้นจำลอง ----
        zb = DECK_TOP + POST_H
        pcb = box(px, py, zb, px + pw, py + pd, zb + 1.6)
        for (x, y) in hol:
            tbm.booleanOperation(pcb, cyl(x, y, zb - 1, zb + 3, M3), DIF)
        term = box(px + 2.5, py + 9.0, zb + 1.6, px + 47.5, py + 19.0, zb + 11.6)
        dl = [('Power board perfboard 50x30 [plan 22]', pcb),
              ('Power board screw terminals 5 mm x9 45x10x10 [assumed] wires face front', term),
              ('Brush MOSFET module 34x17x12 [seller spec, model not bought]', box(q[0], q[1], DECK_TOP, q[2], q[3], DECK_TOP + QH))]
        for (x, y) in hol:
            dl.append(('M3x12 countersunk bolt [ISO 10642] power board @(%.0f,%.0f)' % (x, y), cyl(x, y, DECK_Z, DECK_Z + 12.0, 3.0)))
            dl.append(('M3 hex nut [ISO 4032, round approx] power board @(%.0f,%.0f)' % (x, y), cyl(x, y, zb + 1.6, zb + 4.0, 5.5)))
        bf = mc.features.baseFeatures.add()
        bf.startEdit()
        try:
            for nm, t in dl:
                mc.bRepBodies.add(tbm.copy(t), bf).name = nm
        finally:
            bf.finishEdit()
        sap = design.appearances.itemByName('AD stand-in (not a made part)')
        for i in range(bf.bodies.count):
            if sap:
                bf.bodies.item(i).appearance = sap
        own = [n for n, _ in dl]

        def skip(o, ob):
            return o.component == mc and any(ob.name.startswith(n) for n in own)
        hard = []
        for nm, t in dl:
            hard += ['%s x %s' % (nm[:40], c) for c in clashes(t, skip)]
        for (x, y) in hol:                # น็อตกับขั้วสกรู
            u = cyl(x, y, zb + 1.6, zb + 4.0, 5.5)
            tbm.booleanOperation(u, tbm.copy(term), INT)
            if u.volume * 1000 > 0.1:
                hard.append('น็อต (%.0f,%.0f) x ขั้วสกรู' % (x, y))

        def skip2(o, ob):
            return ob.name == 'Deck_Rear' or (o.component == mc and ob.name.startswith('M3x12 countersunk bolt [ISO 10642] power board'))
        for t in (posts_chk, rails_chk):
            hard += ['เสา/ราง x ' + c for c in clashes(t, skip2)]
        print('ชน: %s' % (hard if hard else 'ไม่มี'))
        if hard:
            raise RuntimeError('ชน: ย้อนกลับ ไม่ save')
        mc.name = 'Upper deck boards v5e (dummy: XL4015, MINI560 x2, Mini360, power board, MOSFET)'
        for nm, t in dl:
            print('  %-75s %s' % (nm[:75], rng(t.boundingBox)))
        rb = rc.bRepBodies.itemByName('Deck_Rear')
        print('Deck_Rear %.1f -> %.1f mm3 lumps %d' % (r0, rb.volume * 1000, rb.lumps.count))
        design.attributes.add('autoDrommate', TAG, '1')
        app.activeDocument.save('autoDrommate: power board 50x30 posts and brush MOSFET 34x17 rails on Deck_Rear (214)')
        print('saved, MOSFET x', pick)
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
