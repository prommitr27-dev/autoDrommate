# งาน 220 (2026-12-02): power board ย้ายสกรู (201,178) → (201,200) ให้ช่องขั้วสกรูขวาสุดโล่ง (งาน 219) · ชน = ย้อน ไม่ save
import traceback
TAG = 'power_board_rear_screws'
NEED = 'pi5_shift_x3'
DECK_Z, DECK_TOP, POST_H, POST_D, M3, CSK_D, CSK_DEP = 50.0, 54.0, 5.0, 7.0, 3.2, 6.5, 1.8
OLD, NEW = (201.0, 178.0), (201.0, 200.0)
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
    print('ไม่พบงาน 217 ในแบบนี้ ไม่แก้')
else:
    start = tl.markerPosition
    try:
        print('version', app.activeDocument.dataFile.versionNumber, 'timeline', start, '/', tl.count)
        rc, rb = find_body('Deck_Rear')
        r0 = rb.volume * 1000
        mc = [o for o in root.occurrences if o.component.name.startswith('Upper deck boards v5e')][0].component
        olds = [mc.bRepBodies.item(i) for i in range(mc.bRepBodies.count) if '@(201,178)' in mc.bRepBodies.item(i).name or mc.bRepBodies.item(i).name.startswith('Power board perfboard')]
        print([b.name for b in olds])
        if len(olds) != 3:
            raise RuntimeError('ชิ้นเดิมต้อง 3')
        p = vol_in(cyl(NEW[0], NEW[1], DECK_Z, DECK_TOP + POST_H, POST_D), rb)
        want = 3.14159 * 3.5 * 3.5 * 9
        if abs(p - want) > 3:
            raise RuntimeError('เสารองใหม่ไม่เต็ม %.1f / %.1f' % (p, want))
        fill = cyl(OLD[0], OLD[1], DECK_Z, DECK_TOP + POST_H, M3 + 0.2)
        tbm.booleanOperation(fill, cyl(OLD[0], OLD[1], DECK_Z, DECK_Z + 2.0, CSK_D + 0.2), UNI)
        combine(rc, 'Deck_Rear', fill, FO.JoinFeatureOperation, 'power board hole fill (201,178)')
        h = cyl(NEW[0], NEW[1], DECK_Z - 1, DECK_TOP + POST_H + 1, M3)
        tbm.booleanOperation(h, tbm.createCylinderOrCone(M(NEW[0], NEW[1], DECK_Z - 0.01), CSK_D / 20.0, M(NEW[0], NEW[1], DECK_Z + CSK_DEP), M3 / 20.0), UNI)
        combine(rc, 'Deck_Rear', h, FO.CutFeatureOperation, 'power board hole (201,200)')
        for b in olds:
            mc.features.removeFeatures.add(b)
        zb = DECK_TOP + POST_H
        pcb = box(155, 174, zb, 205, 204, zb + 1.6)
        for (x, y) in ((159, 200), NEW):
            tbm.booleanOperation(pcb, cyl(x, y, zb - 1, zb + 3, M3), DIF)
        dl = [('Power board perfboard 50x30 [plan 22]', pcb),
              ('M3x14 countersunk bolt [ISO 10642] power board @(201,200)', cyl(NEW[0], NEW[1], DECK_Z, DECK_Z + 14.0, 3.0)),
              ('M3 hex nut [ISO 4032, round approx] power board @(201,200)', cyl(NEW[0], NEW[1], zb + 1.6, zb + 4.0, 5.5))]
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

        def skip(o, ob):
            return o.component == mc and ('power board @' in ob.name or ob.name.startswith('Power board perfboard'))
        hard = []
        for nm, t in dl:
            hard += ['%s x %s' % (nm[:40], c) for c in clashes(t, skip)]
        print('ชน: %s' % (hard if hard else 'ไม่มี'))
        if hard:
            raise RuntimeError('ชน: ย้อนกลับ ไม่ save')
        rb = rc.bRepBodies.itemByName('Deck_Rear')
        print('Deck_Rear %.1f -> %.1f mm3 lumps %d' % (r0, rb.volume * 1000, rb.lumps.count))
        design.attributes.add('autoDrommate', TAG, '1')
        app.activeDocument.save('autoDrommate: power board screws both at rear edge, front terminals clear (220)')
        print('saved')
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
