# งาน 233 (2026-12-12): ราง Mini360 ให้ตรงบอร์ดจริง 16 x 17 สูง 3.5 [จริง Joo 2026-12-12]
# แบบเดิม (งาน 204): ราง Mini360 17 x 11 บน Deck_Front ที่ x 158.3 y 84 (ราง 2 เส้นตาม x สูง 3, ช่องสายรัดกลางราง)
# ใหม่: ยาวตาม x 17 (ขั้ว IN/OUT ปลาย x เหมือนเดิม [สมมติ ทิศบอร์ด]), กว้างตาม y 16 → รางหน้าเดิม y 82–84, รางหลังย้ายไป y 100.4–102.4
# ตรวจ: รางใหม่ไม่ทับเนื้อ Deck_Front เหนือพื้น, ช่องสายรัดใหม่ทะลุพื้นเต็ม, dummy + รางไม่ชนชิ้นใด > 1 mm3 (สายแยกรายงาน)
# ชน = ย้อน timeline ไม่ save
import traceback
TAG = 'mini360_real_16x17_233'
NEED = 'n20_real_size_232'
DECK_Z, DECK_TOP = 50.0, 54.0
RAIL_T, RAIL_H, CLR = 2.0, 3.0, 0.2
MINI_OLD = (158.3, 84.0, 17.0, 11.0)
MINI_NEW = (158.3, 84.0, 17.0, 16.0)
BOARD_H = 3.5

design = adsk.fusion.Design.cast(app.activeProduct)
if design is None:
    raise RuntimeError('เอกสารยังโหลดไม่เสร็จ (design = None)')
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


def comp_by_prefix(pre):
    oc = [o for o in root.occurrences if o.component.name.startswith(pre)]
    if len(oc) != 1:
        raise RuntimeError('ต้องเจอ component "%s" 1 ชิ้น แต่เจอ %d' % (pre, len(oc)))
    if not oc[0].transform2.isEqualTo(adsk.core.Matrix3D.create()):
        raise RuntimeError('transform ไม่ใช่ identity: ' + oc[0].fullPathName)
    return oc[0].component


ok = False
print('version', app.activeDocument.dataFile.versionNumber)
if design.attributes.itemByName('autoDrommate', TAG):
    print('ทำไปแล้ว (ข้าม)')
elif not design.attributes.itemByName('autoDrommate', NEED):
    print('ไม่พบงาน 232 ในแบบนี้ ไม่แก้')
else:
    start = tl.markerPosition
    try:
        fc, fb = find_body('Deck_Front')
        f0 = fb.volume * 1000
        mc = comp_by_prefix('Upper deck boards v5e')
        old_mini = [mc.bRepBodies.item(i) for i in range(mc.bRepBodies.count) if mc.bRepBodies.item(i).name.startswith('Mini360')]
        print('Mini360 dummy เดิม:', [(b.name, rng(b.boundingBox)) for b in old_mini])
        if len(old_mini) != 1:
            raise RuntimeError('ต้องเจอ Mini360 dummy 1 ชิ้น เจอ %d' % len(old_mini))

        def void(t):
            v = tbm.copy(t); tbm.booleanOperation(v, tbm.copy(fb), DIF); return v.volume * 1000

        def solid(t):
            v = tbm.copy(t); tbm.booleanOperation(v, tbm.copy(fb), INT); return v.volume * 1000
        # ---- ตรวจก่อนแก้ ----
        _, s_old, _ = rails_and_slots(*MINI_OLD)
        slot_fill = [box(*(lambda k: (k.minPoint.x * 10, -k.maxPoint.y * 10, DECK_Z, k.maxPoint.x * 10, -k.minPoint.y * 10, DECK_TOP))(t.boundingBox)) for t in s_old]
        for t in slot_fill:
            vv = void(t)
            print('ช่องสายรัดเดิม ว่าง %.1f mm3 (ควร ~50)' % vv)
            if not (40.0 < vv < 55.0):
                raise RuntimeError('ช่องสายรัด Mini360 เดิมไม่ตามคาด')
        rail_cut = [box(MINI_OLD[0] - 0.2, MINI_OLD[1] - RAIL_T - 0.2, DECK_TOP, MINI_OLD[0] + MINI_OLD[2] + 2 * CLR + 0.2, MINI_OLD[1], DECK_TOP + RAIL_H + 0.5),
                    box(MINI_OLD[0] - 0.2, MINI_OLD[1] + MINI_OLD[3] + 2 * CLR, DECK_TOP, MINI_OLD[0] + MINI_OLD[2] + 2 * CLR + 0.2, MINI_OLD[1] + MINI_OLD[3] + 2 * CLR + RAIL_T + 0.2, DECK_TOP + RAIL_H + 0.5)]
        rs = sum(solid(t) for t in rail_cut)
        print('รางเดิม %.1f mm3 (งาน 203 วัดได้ 146.3)' % rs)
        if not (120.0 < rs < 175.0):
            raise RuntimeError('รางเดิม Mini360 ไม่ตามคาด')
        r_chk, s_new, mbox = rails_and_slots(*MINI_NEW)
        for t in r_chk:
            up = tbm.copy(t)
            tbm.booleanOperation(up, box(0, 0, DECK_TOP + 0.05, 250, 250, 80), INT)
            for rc_ in rail_cut:
                tbm.booleanOperation(up, tbm.copy(rc_), DIF)
            vv = solid(up)
            if vv > 1.0:
                raise RuntimeError('รางใหม่ทับเนื้อ Deck_Front เหนือพื้น %.1f mm3 %s' % (vv, rng(up.boundingBox)))
        for t in s_new:
            k = t.boundingBox
            fl = box(k.minPoint.x * 10, -k.maxPoint.y * 10, DECK_Z, k.maxPoint.x * 10, -k.minPoint.y * 10, DECK_TOP)
            # ช่องหน้า (y 82–84) อยู่ที่เดิม = ว่างอยู่แล้ว; ช่องหลังใหม่ต้องเป็นพื้นเต็ม
            sv = solid(fl)
            print('พื้นใต้ช่องสายรัดใหม่ %s: เนื้อ %.1f mm3' % (rng(k), sv))
        # ---- แก้ ----
        combine(fc, 'Deck_Front', union(rail_cut), FO.CutFeatureOperation, 'mini360 17x11 rails cut (233)')
        combine(fc, 'Deck_Front', union(slot_fill), FO.JoinFeatureOperation, 'mini360 17x11 tie slots fill (233)')
        new_rails = union(r_chk)
        rails_chk = tbm.copy(new_rails)
        combine(fc, 'Deck_Front', new_rails, FO.JoinFeatureOperation, 'mini360 16x17 rails (233)')
        combine(fc, 'Deck_Front', union(s_new), FO.CutFeatureOperation, 'mini360 16x17 tie slots (233)')
        fb = fc.bRepBodies.itemByName('Deck_Front')
        print('Deck_Front %.1f -> %.1f mm3, lumps %d' % (f0, fb.volume * 1000, fb.lumps.count))
        for b in old_mini:
            mc.features.removeFeatures.add(b)
        mini_d = [('Mini360 buck (ESP32) 17x16 h3.5 [measured Joo 2026-12-12; IN/OUT at x ends assumed]', box(mbox[0], mbox[1], DECK_TOP, mbox[2], mbox[3], DECK_TOP + BOARD_H))]
        bf = mc.features.baseFeatures.add()
        bf.startEdit()
        try:
            for nm, t in mini_d:
                mc.bRepBodies.add(tbm.copy(t), bf).name = nm
        finally:
            bf.finishEdit()
        sap = design.appearances.itemByName('AD stand-in (not a made part)')
        for i in range(bf.bodies.count):
            if sap:
                bf.bodies.item(i).appearance = sap
        # ---- ตรวจชน ----
        hard, soft = [], []
        for nm, ta in mini_d + [('Mini360 rails 16x17', rails_chk)]:
            for o in root.allOccurrences:
                for j in range(o.bRepBodies.count):
                    ob = o.bRepBodies.item(j)
                    if not ob.isSolid or not ta.boundingBox.intersects(ob.boundingBox):
                        continue
                    if ob.name.startswith('Mini360 buck'):
                        continue
                    if nm.startswith('Mini360 rails') and ob.name == 'Deck_Front':
                        continue
                    t2 = tbm.copy(ta)
                    tbm.booleanOperation(t2, tbm.copy(ob), INT)
                    v = t2.volume * 1000
                    if v > 1.0:
                        s = '%s x %s/%s: %.1f mm3 %s' % (nm[:30], o.component.name[:30], ob.name[:50], v, rng(t2.boundingBox))
                        (soft if o.component.name.startswith('Wiring') else hard).append(s)
        if soft:
            print('ชนสาย (ย้ายสายได้):', soft)
        print('ชน: %s' % (hard if hard else 'ไม่มี'))
        if hard:
            raise RuntimeError('ชน: ย้อนกลับ ไม่ save')
        design.attributes.add('autoDrommate', TAG, '1')
        app.activeDocument.save('autoDrommate: Mini360 real 16x17 h3.5 - rails 17x16 on Deck_Front (233)')
        adsk.doEvents()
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

vp = app.activeViewport
try:
    cam = vp.camera
    cam.target = M(167, 93, 56)
    cam.eye = M(167, 93, 200)
    cam.upVector = V(0, 1, 0)
    cam.isFitView = False
    cam.viewExtents = 6.0
    vp.camera = cam
    vp.refresh()
    adsk.doEvents()
    vp.saveAsImageFile(RESULT_PREFIX + '_mini360.png', 1600, 1000)
    print('ภาพ mini360')
except Exception:
    print('[image failed]\n' + traceback.format_exc())
