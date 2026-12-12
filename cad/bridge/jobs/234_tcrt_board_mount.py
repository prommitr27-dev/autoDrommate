# งาน 234 (2026-12-12): ที่ยึดบอร์ดโมดูล TCRT5000 บน Floor_A ซ้าย/ขวา (ตำแหน่งจากงาน 230, v110)
# บอร์ด 30.5 x 13.5 สูงรวม 12 [จริง Joo 2026-12-12], รู M3 1 รู ขอบรูห่างขอบฝั่งขา header 5 → ศูนย์รู 6.6 จากขอบ [คำนวณ, สมมติรู Ø3.2]
# วางแกนยาวตาม x ที่ y 63; ปลายตัวเซนเซอร์ (ถอดออก ต่อสายลงช่อง IR ที่ x 34.4 / 215.6) หันเข้าหา IR, ปลาย header หันกลางหุ่น
# ยึด: เสาพิมพ์ Ø7 สูง 4 ที่รู + M3x14 เตเปอร์จากใต้พื้น + น็อตบนบอร์ด (พื้น 5 + เสา 4 + PCB 1.6 + น็อต 2.4 = 13 ≤ 14)
#       ปลายตัวเซนเซอร์วางบนแท่นพิมพ์ 6 x 13.5 สูง 4 มีขอบกันหมุน 2 ข้าง (สูงเหนือแท่น 1.5, หนา 1.2)
# เลือกศูนย์บอร์ดตัวแรกในรายการที่: พื้นใต้รูเต็ม (Ø7 z 0.5–4.5 ≥ 98%), พื้นใต้แท่น ≥ 90%, ทุกชิ้นใหม่ไม่ชน > 1 mm3
# ชน = ย้อน timeline ไม่ save
import traceback
TAG = 'tcrt_board_mount_234'
NEED = 'mini360_real_16x17_233'
FLOOR_TOP = 5.0
BL, BW, PCB, BH = 30.5, 13.5, 1.6, 12.0
HOLE_FROM_END = 6.6
POST_D, POST_H, M3 = 7.0, 4.0, 3.2
CSK_D, CSK_DEP = 6.5, 1.8
PAD_L, LIP_H, LIP_T = 6.0, 1.5, 1.2
Y0 = 63.0
CAND_L = [71.0, 79.0, 75.0, 67.0, 83.0, 87.0]     # ศูนย์บอร์ด x ฝั่งซ้าย (230: #1 71, #2 79, #4 87 ที่ y 63)
MIRROR = 250.0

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
    x0, x1 = min(x0, x1), max(x0, x1)
    return tbm.createBox(adsk.core.OrientedBoundingBox3D.create(M((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), V(1, 0, 0), V(0, 1, 0),
                                                                abs(x1 - x0) / 10.0, abs(y1 - y0) / 10.0, abs(z1 - z0) / 10.0))


def cyl(x, y, z0, z1, d):
    return tbm.createCylinderOrCone(M(x, y, z0), d / 20.0, M(x, y, z1), d / 20.0)


def cone(x, y, z0, z1, d0, d1):
    return tbm.createCylinderOrCone(M(x, y, z0), d0 / 20.0, M(x, y, z1), d1 / 20.0)


def union(lst):
    s = tbm.copy(lst[0])
    for t in lst[1:]:
        tbm.booleanOperation(s, tbm.copy(t), UNI)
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
            if v > 1.0:
                s = '%s/%s: %.1f mm3 %s' % (o.component.name[:30], ob.name[:50], v, rng(t2.boundingBox))
                (soft if o.component.name.startswith('Wiring') else hard).append(s)
    return hard, soft


def parts(cx, s):
    """s = +1 ซ้าย (ตัวเซนเซอร์หัน -x), -1 ขวา (หัน +x). คืน (เนื้อพิมพ์เพิ่ม, รูตัด, dummy, จุดรู, กรอบแท่น)"""
    xs = cx - s * BL / 2            # ปลายฝั่งตัวเซนเซอร์
    xh = cx + s * (BL / 2 - HOLE_FROM_END)
    ya, yb = Y0 - BW / 2, Y0 + BW / 2
    zt = FLOOR_TOP + POST_H
    post = cyl(xh, Y0, FLOOR_TOP - 0.3, zt, POST_D)
    pad = box(xs, ya, FLOOR_TOP - 0.3, xs + s * PAD_L, yb, zt)
    lips = [box(xs, ya - LIP_T, FLOOR_TOP - 0.3, xs + s * PAD_L, ya, zt + LIP_H),
            box(xs, yb, FLOOR_TOP - 0.3, xs + s * PAD_L, yb + LIP_T, zt + LIP_H)]
    add = union([post, pad] + lips)
    cut = union([cyl(xh, Y0, -1.0, zt + 0.5, M3), cone(xh, Y0, -0.01, CSK_DEP, CSK_D, CSK_D - 2 * CSK_DEP)])
    tag = 'L' if s > 0 else 'R'
    pcb = box(cx - BL / 2, ya, zt, cx + BL / 2, yb, zt + PCB)
    tbm.booleanOperation(pcb, cyl(xh, Y0, zt - 1, zt + PCB + 1, M3), DIF)
    dm = [('TCRT5000 module PCB 30.5x13.5 [measured Joo 2026-12-12] %s' % tag, pcb),
          ('TCRT5000 module parts envelope to h12 total (pot, header) [measured Joo, assumed shape] %s' % tag,
           box(cx - BL / 2 + 1.0, ya + 1.0, zt + PCB, cx + BL / 2 - 1.0, yb - 1.0, zt + BH)),
          ('M3x14 countersunk bolt [ISO 10642] TCRT board %s' % tag, cyl(xh, Y0, 0.0, 14.0, 3.0)),
          ('M3 hex nut [ISO 4032, round approx] TCRT board %s' % tag, cyl(xh, Y0, zt + PCB, zt + PCB + 2.4, 6.4))]
    return add, cut, dm, (xh, Y0), (xs, ya, xs + s * PAD_L, yb)


ok = False
print('version', app.activeDocument.dataFile.versionNumber)
if design.attributes.itemByName('autoDrommate', TAG):
    print('ทำไปแล้ว (ข้าม)')
elif not design.attributes.itemByName('autoDrommate', NEED):
    print('ไม่พบงาน 233 ในแบบนี้ ไม่แก้')
else:
    start = tl.markerPosition
    try:
        fc, fb = find_body('Floor_A')
        f0 = fb.volume * 1000
        print('Floor_A %s %.1f mm3' % (rng(fb.boundingBox), f0))
        top = vol_in(box(60, 60, FLOOR_TOP - 0.2, 62, 62, FLOOR_TOP), fb), vol_in(box(60, 60, FLOOR_TOP, 62, 62, FLOOR_TOP + 0.2), fb)
        print('เช็กผิวบนพื้น z 5 ที่ (61,61): ใต้ %.2f เหนือ %.2f mm3 (ควร ~0.8 / ~0)' % top)
        full_hole = 3.14159 * 3.5 ** 2 * 4.0

        def skip_new(o, ob):
            return ob.name == 'Floor_A' or ob.name.startswith('TCRT5000 module') or 'TCRT board' in ob.name

        picks = {}
        for side, s in (('LEFT', +1), ('RIGHT', -1)):
            for cl in CAND_L:
                cx = cl if s > 0 else MIRROR - cl
                add, cut, dm, (xh, yh), pr = parts(cx, s)
                fh = vol_in(cyl(xh, yh, 0.5, 4.5, POST_D), fb)
                pad_full = vol_in(box(pr[0], pr[1], 0.5, pr[2], pr[3], 4.5), fb)
                pad_need = abs(pr[2] - pr[0]) * abs(pr[3] - pr[1]) * 4.0
                msg = []
                if fh < 0.98 * full_hole:
                    msg.append('พื้นใต้รูไม่เต็ม %.0f/%.0f' % (fh, full_hole))
                if pad_full < 0.9 * pad_need:
                    msg.append('พื้นใต้แท่น %.0f/%.0f' % (pad_full, pad_need))
                if not msg:
                    up = tbm.copy(add)
                    tbm.booleanOperation(up, box(0, 0, FLOOR_TOP + 0.05, 250, 250, 40), INT)
                    if vol_in(up, fb) > 1.0:
                        msg.append('เสา/แท่นทับเนื้อ Floor_A เหนือผิว')
                    for nm, t in [('mount', up)] + dm:
                        h, so = clashes(t, skip_new)
                        msg += ['%s x %s' % (nm[:25], c) for c in h]
                        if so:
                            print('  %s ศูนย์ %.0f %s ชนสาย (ย้ายสายได้): %s' % (side, cx, nm[:25], so))
                print('%s ศูนย์บอร์ด (%.1f, %.1f) รู (%.1f, %.1f): %s' % (side, cx, Y0, xh, yh, msg if msg else 'ผ่าน'))
                if not msg:
                    picks[side] = (cx, s)
                    break
        if len(picks) != 2:
            raise RuntimeError('ไม่มีตำแหน่งผ่านครบ 2 ฝั่ง: %s' % picks)
        dcomp = None
        for o in root.occurrences:
            if o.component.name.startswith('TCRT5000 module boards'):
                dcomp = o.component
        if dcomp is None:
            occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
            dcomp = occ.component
            dcomp.name = 'TCRT5000 module boards (dummy) + M3 (234)'
        alld = []
        for side, (cx, s) in picks.items():
            add, cut, dm, hp, pr = parts(cx, s)
            combine(fc, 'Floor_A', add, FO.JoinFeatureOperation, 'TCRT board post+pad %s (234)' % side)
            combine(fc, 'Floor_A', cut, FO.CutFeatureOperation, 'TCRT board M3 csk hole %s (234)' % side)
            alld += dm
        bf = dcomp.features.baseFeatures.add()
        bf.startEdit()
        try:
            for nm, t in alld:
                dcomp.bRepBodies.add(tbm.copy(t), bf).name = nm
        finally:
            bf.finishEdit()
        sap = design.appearances.itemByName('AD stand-in (not a made part)')
        for i in range(bf.bodies.count):
            if sap:
                bf.bodies.item(i).appearance = sap
        fb = fc.bRepBodies.itemByName('Floor_A')
        print('Floor_A %.1f -> %.1f mm3, lumps %d' % (f0, fb.volume * 1000, fb.lumps.count))
        for side, (cx, s) in picks.items():
            _, _, _, (xh, yh), _ = parts(cx, s)
            print('  รู %s (%.1f, %.1f) เนื้อในรู %.2f mm3 (ควร ~0)' % (side, xh, yh, vol_in(cyl(xh, yh, 0.5, FLOOR_TOP + POST_H - 0.5, 2.9), fb)))
        design.attributes.add('autoDrommate', TAG, '%s' % {k: v[0] for k, v in picks.items()})
        app.activeDocument.save('autoDrommate: TCRT5000 module board mounts on Floor_A - post+M3x14 csk at header end, pad with lips at sensor end (234)')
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
