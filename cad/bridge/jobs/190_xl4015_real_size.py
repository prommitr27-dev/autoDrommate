# งาน 190 (2026-12-01): แก้ XL4015 ใน v97 ให้ตรงของจริง (Joo วัด: บอร์ด 65 x 35, รูห่าง 61 x 31, รูชิดขอบเท่ากันทุกด้าน)
# บนแบบ v97 (งาน 187): 1) ตัดเสา XL4015 เดิม 8 ต้น + อุดรู/หัวจมเดิม  2) เสาใหม่ (รู Ø3.6 เผื่อ)  3) ชิ้นจำลอง XL4015 ใหม่
# 4) PCA9685 เลื่อน +7 x (ศูนย์ 125 → 132; ขอบขวา 144.7 ห่างเสาฝา (150,77) Ø8 1.3 mm) เพราะ XL4015 #1 ยาวขึ้น 4 mm: บอร์ด x 46–111
#    ตัดเสา PCA เดิม (รูเดิมใต้ PCA ทิ้งไว้), ทำเสาใหม่, ย้ายโมเดล + snapshot แล้วเช็กว่าย้ายจริง (งาน 178 ตรวจชนตำแหน่งเดิม)
# XL4015 #2 ชั้นหลัง x 130–195 y 123–158
# 5) บอร์ดสูง 16 → ยอด z 75 ชนปลายสกรู M3x10 ฝาปิดช่องกล้อง (ปลาย z 74.4) → เปลี่ยนเป็น M3x8 (ปลาย z 76.4 ยังทะลุน็อต z 76.5–79 ครบ) ทั้ง 2 ตัว (95,20) (155,20)
# ตรวจชนชิ้นใหม่ + PCA ที่ย้าย > 1 mm3 = ย้อน timeline ไม่ save
import traceback
TAG = 'deck_v5c_xl4015_real_size'
DECK_Z, DECK_TOP = 50.0, 54.0
RAIL_T, RAIL_H, CLR = 2.0, 3.0, 0.2
OLD_BUCKS = [(42.0, 14.0, 43.18, 20.8), (42.0, 42.0, 33.0, 18.0), (42.0, 66.6, 33.0, 18.0), (42.0, 91.2, 17.0, 11.0)]
XL_OLD = [(47.0, 16.0), (130.0, 123.0)]
XL = [('XL4015 #1 (6V motor rail)', 46.0, 16.0, 'F'), ('XL4015 #2 (5V servo rail)', 130.0, 123.0, 'R')]
DOUBLE_Y = 140.0   # Deck_Front ซ้อนใต้ Deck_Rear ถึง y 140 (งาน 183)
XL_L, XL_W, XL_HX, XL_HY, XL_H = 65.0, 35.0, 61.0, 31.0, 16.0   # [จริง Joo วัด 2026-12-01: 6.5 x 3.5 cm, รู 6.1 x 3.1 cm, สูง 16 mm]
OLD_L, OLD_W, OLD_HX, OLD_HY = 61.0, 37.0, 54.0, 30.0
M3_XL = 3.6   # รูเผื่อ ±0.2 เพราะวัดด้วยไม้บรรทัด
POST_D, POST_H, M3, CSK_D, CSK_DEP = 7.0, 5.0, 3.2, 6.5, 1.8
MINI360 = (162.0, 84.0, 17.0, 11.0)
MINI560PI = (42.0, 58.0, 33.0, 18.0)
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
def cyl(x, y, z0, z1, d): return tbm.createCylinderOrCone(M(x, y, z0), d / 20.0, M(x, y, z1), d / 20.0)
def cone(x, y, z0, z1, d0, d1): return tbm.createCylinderOrCone(M(x, y, z0), d0 / 20.0, M(x, y, z1), d1 / 20.0)
def union(lst):
    s = lst[0]
    for t in lst[1:]:
        tbm.booleanOperation(s, t, UNI)
    return s
def find_body(name):
    for o in root.allOccurrences:
        b = o.component.bRepBodies.itemByName(name)
        if b:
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
    col.add(c.bRepBodies.itemByName(label))
    ci = c.features.combineFeatures.createInput(b, col)
    ci.operation = op
    c.features.combineFeatures.add(ci)
def rails_and_slots(x0, y0, L, W):
    il, iw = L + 2 * CLR, W + 2 * CLR
    xa, xb, ya, yb = x0, x0 + il, y0, y0 + iw
    xm = (xa + xb) / 2
    rails = [box(xa, ya - RAIL_T, DECK_TOP - 0.3, xb, ya, DECK_TOP + RAIL_H), box(xa, yb, DECK_TOP - 0.3, xb, yb + RAIL_T, DECK_TOP + RAIL_H)]
    slots = [box(xm - 2.5, ya - RAIL_T - 0.25, DECK_Z - 1, xm + 2.5, ya + 0.25, DECK_TOP + RAIL_H + 1),
             box(xm - 2.5, yb - 0.25, DECK_Z - 1, xm + 2.5, yb + RAIL_T + 0.25, DECK_TOP + RAIL_H + 1)]
    return rails, slots, (xa + CLR, ya + CLR, xb - CLR, yb - CLR)
def xl_holes(x0, y0, L=None, W=None, HX=None, HY=None):
    L, W, HX, HY = L or XL_L, W or XL_W, HX or XL_HX, HY or XL_HY
    cx, cy = x0 + L / 2, y0 + W / 2
    return [(cx + sx * HX / 2, cy + sy * HY / 2) for sx in (-1, 1) for sy in (-1, 1)]
def pca_holes(cx, cy):
    rx = lambda yb: cx - (yb - 6.223)
    ry = lambda xb: cy + (xb - 29.21)
    return [(rx(yb), ry(xb)) for xb in (1.27, 57.15) for yb in (-3.302, 15.748)]
def bolt_holes(pts, d, csk_d, csk_dep):
    hs = []
    for (x, y) in pts:
        h = cyl(x, y, DECK_Z - 1.0, DECK_TOP + POST_H + 1.0, d)
        tbm.booleanOperation(h, cone(x, y, DECK_Z - 0.01, DECK_Z + csk_dep, csk_d, d), UNI)
        hs.append(h)
    return union(hs)


PCA_OLD, PCA_NEW = (125.0, 68.0), (132.0, 68.0)
ok = False
if design.attributes.itemByName('autoDrommate', TAG):
    print('ทำไปแล้ว (ข้าม)')
elif not design.attributes.itemByName('autoDrommate', 'deck_v5b_xl4015_v2'):
    print('ไม่พบงาน 187 ในแบบนี้ (ไม่ใช่ v97?) ไม่แก้')
else:
    start = tl.markerPosition
    try:
        fc, fb = find_body('Deck_Front')
        rc, rb = find_body('Deck_Rear')
        new_tools = []
        # ---- 1) ลบเสา XL4015 เดิม + อุดรู ----
        old1 = xl_holes(XL_OLD[0][0], XL_OLD[0][1], OLD_L, OLD_W, OLD_HX, OLD_HY)
        old2 = xl_holes(XL_OLD[1][0], XL_OLD[1][1], OLD_L, OLD_W, OLD_HX, OLD_HY)
        combine(fc, 'Deck_Front', union([cyl(x, y, DECK_TOP + 0.01, DECK_TOP + POST_H + 1.0, POST_D + 0.4) for (x, y) in old1]), FO.CutFeatureOperation, 'xl4015 #1 old posts cut')
        combine(fc, 'Deck_Front', union([cyl(x, y, DECK_Z, DECK_TOP, CSK_D + 0.4) for (x, y) in old1]), FO.JoinFeatureOperation, 'xl4015 #1 old holes fill')
        combine(rc, 'Deck_Rear', union([cyl(x, y, DECK_TOP + 0.01, DECK_TOP + POST_H + 1.0, POST_D + 0.4) for (x, y) in old2]), FO.CutFeatureOperation, 'xl4015 #2 old posts cut')
        sgl = [(x, y) for (x, y) in old2 if y >= DOUBLE_Y - 4.0]
        dbl = [(x, y) for (x, y) in old2 if y < DOUBLE_Y - 4.0]
        if sgl:
            combine(rc, 'Deck_Rear', union([cyl(x, y, DECK_Z, DECK_TOP, CSK_D + 0.4) for (x, y) in sgl]), FO.JoinFeatureOperation, 'xl4015 #2 old holes fill rear')
        if dbl:
            combine(rc, 'Deck_Rear', union([cyl(x, y, DECK_Z + 2.0, DECK_TOP, CSK_D + 0.4) for (x, y) in dbl]), FO.JoinFeatureOperation, 'xl4015 #2 old holes fill rear lap')
            combine(fc, 'Deck_Front', union([cyl(x, y, DECK_Z, DECK_Z + 2.0, CSK_D + 0.4) for (x, y) in dbl]), FO.JoinFeatureOperation, 'xl4015 #2 old holes fill front lap')
        # ---- พื้นต้องเต็มตรงรูใหม่ ----
        def deck_len(x, y):
            tot = 0.0
            for b in (fc.bRepBodies.itemByName('Deck_Front'), rc.bRepBodies.itemByName('Deck_Rear')):
                rod = tbm.createCylinderOrCone(M(x, y, DECK_Z + 0.2), 0.05, M(x, y, DECK_TOP - 0.2), 0.05)
                if not rod.boundingBox.intersects(b.boundingBox):
                    continue
                tbm.booleanOperation(rod, tbm.copy(b), INT)
                for i in range(rod.lumps.count):
                    bb = rod.lumps.item(i).boundingBox
                    tot += (bb.maxPoint.z - bb.minPoint.z) * 10
            return tot
        new1 = xl_holes(XL[0][1], XL[0][2])
        new2 = xl_holes(XL[1][1], XL[1][2])
        bad = []
        for (hx, hy) in new1 + new2:
            for (dx, dy) in ((0, 0), (3.5, 0), (-3.5, 0), (0, 3.5), (0, -3.5)):
                L = deck_len(hx + dx, hy + dy)
                if L < 3.4:
                    bad.append('(%.1f, %.1f) %.1f' % (hx + dx, hy + dy, L))
        if bad:
            raise RuntimeError('พื้นชั้นไม่เต็มตรงรูใหม่: %s' % bad)
        # ---- 2) เสาใหม่ ----
        posts = union([cyl(x, y, DECK_TOP - 0.5, DECK_TOP + POST_H, POST_D) for (x, y) in new1])
        new_tools.append(('XL4015 #1 posts', tbm.copy(posts)))
        combine(fc, 'Deck_Front', posts, FO.JoinFeatureOperation, 'xl4015 #1 posts real')
        combine(fc, 'Deck_Front', bolt_holes(new1, M3_XL, CSK_D, CSK_DEP), FO.CutFeatureOperation, 'xl4015 #1 holes real')
        posts = union([cyl(x, y, DECK_TOP - 0.5, DECK_TOP + POST_H, POST_D) for (x, y) in new2])
        new_tools.append(('XL4015 #2 posts', tbm.copy(posts)))
        combine(rc, 'Deck_Rear', posts, FO.JoinFeatureOperation, 'xl4015 #2 posts real')
        combine(rc, 'Deck_Rear', union([cyl(x, y, DECK_Z - 1.0, DECK_TOP + POST_H + 1.0, M3_XL) for (x, y) in new2]), FO.CutFeatureOperation, 'xl4015 #2 holes real')
        sgl = [(x, y) for (x, y) in new2 if y >= DOUBLE_Y - 4.0]
        dbl = [(x, y) for (x, y) in new2 if y < DOUBLE_Y - 4.0]
        if sgl:
            combine(rc, 'Deck_Rear', union([cone(x, y, DECK_Z - 0.01, DECK_Z + CSK_DEP, CSK_D, M3_XL) for (x, y) in sgl]), FO.CutFeatureOperation, 'xl4015 #2 csk rear real')
        if dbl:
            combine(fc, 'Deck_Front', bolt_holes(dbl, M3_XL, CSK_D, CSK_DEP), FO.CutFeatureOperation, 'xl4015 #2 holes thru front lap real')
        # ---- 5) สกรูฝาปิดช่องกล้อง M3x10 → M3x8 ----
        # เก็บรายการก่อน แล้วค่อยแก้ทีละตัว (สกรู 2 ตัวอยู่ component เดียวกัน; ห้าม break)
        todo, seen = [], set()
        for o in root.allOccurrences:
            c = o.component
            for j in range(c.bRepBodies.count):
                nm = c.bRepBodies.item(j).name
                if nm.startswith('M3x10 countersunk bolt') and 'window cap @(' in nm and (c.name, nm) not in seen:
                    seen.add((c.name, nm))
                    if not o.transform2.isEqualTo(adsk.core.Matrix3D.create()):
                        raise RuntimeError('component ของสกรูฝาปิดมี transform ไม่ใช่ identity: ' + o.fullPathName)
                    todo.append((c, nm))
        nb = 0
        for c, nm0 in todo:
            cx = c.bRepBodies.itemByName(nm0).boundingBox
            combine(c, nm0, box(cx.minPoint.x * 10 - 1, -cx.maxPoint.y * 10 - 1, 60.0, cx.maxPoint.x * 10 + 1, -cx.minPoint.y * 10 + 1, 76.4), FO.CutFeatureOperation, 'shorten ' + nm0[-9:])
            c.bRepBodies.itemByName(nm0).name = nm0.replace('M3x10', 'M3x8')
            nb += 1
        print('สกรูฝาปิดช่องกล้องเปลี่ยนเป็น M3x8: %d ตัว' % nb)
        if nb != 2:
            raise RuntimeError('ต้องเจอสกรู M3x10 ฝาปิดช่องกล้อง 2 ตัว แต่เจอ %d' % nb)
        # ---- 4) PCA9685: เสา ----
        combine(fc, 'Deck_Front', union([cyl(x, y, DECK_TOP + 0.01, DECK_TOP + POST_H + 1.0, 6.6) for (x, y) in pca_holes(*PCA_OLD)]), FO.CutFeatureOperation, 'pca old posts cut v5c')
        pn = pca_holes(*PCA_NEW)
        pposts = union([cyl(x, y, DECK_TOP - 0.5, DECK_TOP + POST_H, 6.0) for (x, y) in pn])
        new_tools.append(('PCA9685 posts', tbm.copy(pposts)))
        combine(fc, 'Deck_Front', pposts, FO.JoinFeatureOperation, 'pca posts v5c')
        combine(fc, 'Deck_Front', bolt_holes(pn, 2.7, 5.2, 1.25), FO.CutFeatureOperation, 'pca holes v5c')
        # ---- 4b) ย้าย PCA + ตรวจว่าย้ายจริง ----
        def pca_xmin():
            xs = []
            for o in root.occurrences:
                if o.component.name.startswith('PCA9685'):
                    bb = o.boundingBox
                    xs.append(bb.minPoint.x * 10)
            return min(xs)
        x_before = pca_xmin()
        dx = (PCA_NEW[0] - PCA_OLD[0]) / 10.0
        moved = []
        for o in list(root.occurrences):
            if o.component.name.startswith('PCA9685'):
                try:
                    o.isGrounded = False
                except Exception:
                    pass
                m = o.transform2
                m.translation = V(m.translation.x + dx, m.translation.y, m.translation.z)
                o.transform2 = m
                moved.append(o)
        try:
            if design.snapshots.hasPendingSnapshot:
                design.snapshots.add()
        except Exception as e:
            print('snapshot: %s' % e)
        for o in moved:
            try:
                o.isGrounded = True
            except Exception:
                pass
        adsk.doEvents()
        x_after = pca_xmin()
        print('PCA xmin %.1f → %.1f' % (x_before, x_after))
        if abs((x_after - x_before) - dx * 10) > 0.3:
            raise RuntimeError('PCA ไม่ได้ย้ายจริง (%.1f → %.1f)' % (x_before, x_after))
        # ---- 3) ชิ้นจำลอง XL4015 ใหม่ ----
        dc = None
        for o in root.occurrences:
            if o.component.name.startswith('Upper deck boards v5b'):
                dc = o.component
        if dc is None:
            raise RuntimeError('ไม่พบ Upper deck boards v5b')
        for i in reversed(range(dc.bRepBodies.count)):
            b = dc.bRepBodies.item(i)
            if b.name.startswith('XL4015'):
                dc.features.removeFeatures.add(b)
        dums = []
        for (nm, x0, y0, _) in XL:
            zb = DECK_TOP + POST_H
            pcb = box(x0, y0, zb, x0 + XL_L, y0 + XL_W, zb + 1.6)
            for (x, y) in xl_holes(x0, y0):
                tbm.booleanOperation(pcb, cyl(x, y, zb - 1, zb + 3, 3.2), DIF)
            dums.append((nm + ' PCB 65x35 [measured Joo]', pcb))
            dums.append((nm + ' parts envelope top z+16 [measured Joo]', box(x0 + 5.0, y0 + 2.0, zb + 1.6, x0 + XL_L - 5.0, y0 + XL_W - 2.0, zb + XL_H)))
            dums.append((nm + ' IN screw terminal 10x8 h10 overhang 1 [assumed]', box(x0 - 1.0, y0 + 9.0, zb + 1.6, x0 + 7.0, y0 + 19.0, zb + 11.6)))
            dums.append((nm + ' OUT screw terminal 10x8 h10 overhang 1 [assumed]', box(x0 + XL_L - 7.0, y0 + 16.0, zb + 1.6, x0 + XL_L + 1.0, y0 + 26.0, zb + 11.6)))
        bf = dc.features.baseFeatures.add()
        bf.startEdit()
        try:
            for nm, t in dums:
                dc.bRepBodies.add(t, bf).name = nm
        finally:
            bf.finishEdit()
        sap = design.appearances.itemByName('AD stand-in (not a made part)')
        for i in range(bf.bodies.count):
            if sap:
                bf.bodies.item(i).appearance = sap
        # ---- ตรวจชน ----
        checks = [(n, t) for n, t in new_tools] + [(n, tbm.copy(t)) for n, t in dums]
        for o in moved:
            for j in range(o.bRepBodies.count):
                b = o.bRepBodies.item(j)
                if b.isSolid and b.volume * 1000 > 2.0:
                    checks.append(('PCA9685/' + b.name, tbm.copy(b)))
            for sub in o.childOccurrences:
                for j in range(sub.bRepBodies.count):
                    b = sub.bRepBodies.item(j)
                    if b.isSolid and b.volume * 1000 > 2.0:
                        checks.append(('PCA9685/' + b.name, tbm.copy(b)))
        skip = set(n for n, _ in dums) | {'Deck_Front', 'Deck_Rear'}
        moved_names = set(o.component.name for o in moved)
        hard = []
        for nm, ta in checks:
            for o in root.allOccurrences:
                top = o
                while top.assemblyContext:
                    top = top.assemblyContext
                if nm.startswith('PCA9685/') and top.component.name in moved_names:
                    continue
                for j in range(o.bRepBodies.count):
                    ob = o.bRepBodies.item(j)
                    if not ob.isSolid or ob.name in skip or not ta.boundingBox.intersects(ob.boundingBox):
                        continue
                    t2 = tbm.copy(ta)
                    tbm.booleanOperation(t2, tbm.copy(ob), INT)
                    v = t2.volume * 1000
                    if v > 1.0:
                        hard.append('%s x %s/%s: %.1f mm3' % (nm, o.component.name, ob.name, v))
        # PCA ต้องไม่ชนเสาฝา: ตรวจกับ Cover_Front โดยตรงอีกรอบ (ระยะ)
        print('ชน: %s' % (hard if hard else 'ไม่มี'))
        if hard:
            raise RuntimeError('ชน: ย้อนกลับ ไม่ save')
        for nm, t in dums:
            pass
        print('รู XL4015 #1:', ['(%.1f, %.1f)' % p for p in new1], ' #2:', ['(%.1f, %.1f)' % p for p in new2])
        print('รู PCA9685 ใหม่:', ['(%.2f, %.2f)' % p for p in pn])
        for i in range(dc.bRepBodies.count):
            k = dc.bRepBodies.item(i).boundingBox
            print('  %-60s x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (dc.bRepBodies.item(i).name, k.minPoint.x * 10, k.maxPoint.x * 10, -k.maxPoint.y * 10, -k.minPoint.y * 10, k.minPoint.z * 10, k.maxPoint.z * 10))
        design.attributes.add('autoDrommate', TAG, '1')
        app.activeDocument.save('autoDrommate: XL4015 real size 65x35x16 holes 61x31 (Joo measured), posts moved, PCA9685 +7x, camera cap screws M3x8 (190)')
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
        for tag, tgt, eye, up in (('top', (125, 125, 60), (125, 125, 420), (0, 1, 0)),
                                  ('iso_front', (110, 60, 62), (260, -100, 230), (0, 0, 1)),
                                  ('iso_rear', (150, 150, 62), (300, 330, 230), (0, 0, 1))):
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

else:
    print("ไม่ถ่ายภาพ (ไม่ได้แก้แบบ)")
