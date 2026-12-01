# งาน 217 (2026-12-01): เลื่อน Pi 5 +3 mm ทาง x ให้ปลั๊ก USB-C (กว้างสุด 12.35 [สเปก USB-C], กลาง x 41.2 → 44.2) พ้นผนังซุ้มล้อในฝาหลัง x 37.0 (งาน 215/216)
# อุดรูเสา M2.5 เดิม 4 รู + เจาะใหม่รูปแบบเดียวกัน (อ่านรูเดิมก่อนว่ามีหัวจมไหม) · แก้ชิ้นจำลองสกรู power board M3x12 → M3x14 (4+5+1.6+2.4 = 13)
# ชน > 1 mm3 = ย้อน ไม่ save
import traceback
import math
TAG = 'pi5_shift_x3'
NEED = 'power_board_mosfet_v1'
DECK_Z, DECK_TOP = 50.0, 54.0
DX = 3.0
OLDP = [(33.5, 153.5), (91.5, 153.5), (33.5, 202.5), (91.5, 202.5)]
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
    print('ไม่พบงาน 214 ในแบบนี้ ไม่แก้')
else:
    start = tl.markerPosition
    try:
        print('version', app.activeDocument.dataFile.versionNumber, 'timeline', start, '/', tl.count)
        rc, rb = find_body('Deck_Rear')
        r0 = rb.volume * 1000

        def void(t):
            return t.volume * 1000 - vol_in(t, rb)
        # ---- อ่านรูเดิม ----
        kinds = []
        for (x, y) in OLDP:
            low = void(cyl(x, y, 50.0, 50.2, 7.0)) / 0.2      # พื้นที่รูที่ผิวล่าง
            mid = void(cyl(x, y, 52.4, 52.6, 7.0)) / 0.2
            top = void(cyl(x, y, 53.8, 54.0, 7.0)) / 0.2
            d = [2 * math.sqrt(max(a, 0) / math.pi) for a in (low, mid, top)]
            kinds.append(d)
            print('รูเดิม (%.1f,%.1f) Ø ล่าง %.2f กลาง %.2f บน %.2f' % (x, y, *d))
        if any(not (2.4 < d[1] < 3.3) or not (2.4 < d[2] < 3.3) for d in kinds):
            raise RuntimeError('รูเดิมไม่ตามคาด')
        csk = all(d[0] > 4.0 for d in kinds)
        hd = round(sum(d[1] for d in kinds) / 4, 1)
        print('หัวจม', csk, 'รู Ø', hd)
        po = [o for o in root.occurrences if o.component.name.startswith('RPi5 board')]
        if len(po) != 1:
            raise RuntimeError('RPi5 dummy %d ชิ้น' % len(po))
        po = po[0]
        pc = po.component
        pm = po.transform2
        print('Pi occurrence translation', [round(v * 10, 2) for v in pm.translation.asArray()], 'bodies', [po.bRepBodies.item(i).name for i in range(po.bRepBodies.count)])
        bx0 = min(po.bRepBodies.item(i).boundingBox.minPoint.x for i in range(po.bRepBodies.count)) * 10
        NEW = [(x + DX, y) for (x, y) in OLDP]
        # ---- อุด + เจาะ ----
        combine(rc, 'Deck_Rear', union([cyl(x, y, DECK_Z, DECK_TOP, 6.0) for (x, y) in OLDP]), FO.JoinFeatureOperation, 'pi old holes fill')
        rb = rc.bRepBodies.itemByName('Deck_Rear')
        for (x, y) in NEW:
            m = void(cyl(x, y, DECK_Z, DECK_TOP, 7.0))
            print('พื้นรูใหม่ (%.1f,%.1f) ขาด %.1f' % (x, y, m))
            if m > 1.0:
                raise RuntimeError('พื้นไม่เต็มตรงรูใหม่')
        hs = []
        for (x, y) in NEW:
            h = cyl(x, y, DECK_Z - 1, DECK_TOP + 1, hd)
            if csk:
                tbm.booleanOperation(h, tbm.createCylinderOrCone(M(x, y, DECK_Z - 0.01), 2.6 / 10.0, M(x, y, DECK_Z + 1.25), hd / 20.0), UNI)
            hs.append(h)
        combine(rc, 'Deck_Rear', union(hs), FO.CutFeatureOperation, 'pi holes +3x')
        # ---- ชิ้นจำลอง Pi ----
        try:
            po.isGrounded = False
        except Exception:
            pass
        pm.translation = V(pm.translation.x + DX / 10.0, pm.translation.y, pm.translation.z)
        po.transform2 = pm
        if design.snapshots.hasPendingSnapshot:
            design.snapshots.add()
        try:
            po.isGrounded = True
        except Exception:
            pass
        adsk.doEvents()
        bx1 = min(po.bRepBodies.item(i).boundingBox.minPoint.x for i in range(po.bRepBodies.count)) * 10
        print('Pi xmin %.1f -> %.1f' % (bx0, bx1))
        if abs(bx1 - bx0 - DX) > 0.1:
            raise RuntimeError('Pi ไม่ได้ย้ายจริง')
        new = [(po.bRepBodies.item(i).name, tbm.copy(po.bRepBodies.item(i))) for i in range(po.bRepBodies.count)]
        mocc = [o for o in root.occurrences if o.component.name.startswith('Upper deck boards v5e')]
        mc = mocc[0].component
        olds = [mc.bRepBodies.item(i) for i in range(mc.bRepBodies.count) if mc.bRepBodies.item(i).name.startswith('M3x12 countersunk bolt [ISO 10642] power board')]
        if len(olds) != 2:
            raise RuntimeError('สกรู power board ต้อง 2 ตัว')
        for b in olds:
            mc.features.removeFeatures.add(b)
        sc = [('M3x14 countersunk bolt [ISO 10642] power board @(%d,%d)' % (x, y), cyl(x, y, DECK_Z, DECK_Z + 14.0, 3.0)) for (x, y) in ((159, 200), (201, 178))]
        sap = design.appearances.itemByName('AD stand-in (not a made part)')
        for comp, dl in ((mc, sc),):
            bf = comp.features.baseFeatures.add()
            bf.startEdit()
            try:
                for nm, t in dl:
                    comp.bRepBodies.add(tbm.copy(t), bf).name = nm
            finally:
                bf.finishEdit()
            for i in range(bf.bodies.count):
                if sap:
                    bf.bodies.item(i).appearance = sap
        # ---- ตรวจชน: Pi + พอร์ต + ปลั๊ก + หัวสกรูใต้ชั้น ----
        chk = list(new)
        chk += [('พอร์ต USB/LAN ยื่น 3.1 สูง 17.5', box(118.0, 152.0, 61.6, 121.1, 205.0, 79.1)),
                ('ปลั๊ก USB-C หน้า 12.35x25x8', box(44.2 - 6.18, 125, 58.5, 44.2 + 6.18, 150, 67.0)),
                ('ปลั๊ก USB-A ชุดหลัง 35', box(121.1, 190, 61.8, 156.1, 204, 79.0))]
        if not csk:
            chk += [('หัวสกรู M2.5 ใต้ชั้น (%.1f,%.1f)' % p, cyl(p[0], p[1], DECK_Z - 2.0, DECK_Z - 0.05, 5.0)) for p in NEW]

        def skip(o, ob):
            return o.component == pc
        hard = []
        for nm, t in chk + sc:
            def sk(o, ob, nm=nm):
                return o.component == pc or (o.component == mc and ob.name.startswith(('M3x14 countersunk bolt [ISO 10642] power board', 'M3 hex nut [ISO 4032, round approx] power board')) and nm.startswith('M3x14'))
            hard += ['%s x %s' % (nm[:40], c) for c in clashes(t, sk)]
        print('ชน: %s' % (hard if hard else 'ไม่มี'))
        if hard:
            raise RuntimeError('ชน: ย้อนกลับ ไม่ save')
        for nm, t in new:
            print('  %-60s %s' % (nm[:60], rng(t.boundingBox)))
        rb = rc.bRepBodies.itemByName('Deck_Rear')
        print('Deck_Rear %.1f -> %.1f mm3 lumps %d' % (r0, rb.volume * 1000, rb.lumps.count))
        design.attributes.add('autoDrommate', TAG, '1')
        app.activeDocument.save('autoDrommate: Pi 5 +3x so front USB-C plug clears wheel-arch wall, power board M3x14 (217)')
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
