# งาน 187 (2026-12-01) = 185 รอบ 2 (185 หยุดที่ตรวจพื้น: เสา (104.5,15.5) ทับหัวจมสกรูกระจัง (100,14))
# งาน 185 (2026-12-01): ผังชั้นบน v5b — แทนงาน 178 (ชนเสาฝา (100,77)/(150,77), งาน 181/183) ผังรูป engineering_project/layout/layout_upper_v5b_xl4015.png
# Joo ยืนยัน XL4015 x2 ("1.ถูก 2.จัดมา"); v5b รอ Joo OK ก่อนรัน
# XL4015 มีจอ (HW-316E): PCB 61 x 37, รู Ø3.2 [สเปก tinytronics]; ระยะรู 54 x 30 [สมมติ ต้องวัด]; ความสูงชิ้นจำลอง 15 [สมมติ: ใต้สกรูฝาปิดช่องกล้อง (95,20) ได้ไม่เกิน 15.4]
# Deck_Front: ลบรางสวม buck v4 + อุดช่องสายรัดเดิม; เสา XL4015 #1 (บอร์ด x 47–108 y 16–53, รอบ 2: พ้นหัวจมสกรูกระจัง (100,14)); รางสวม MINI560 Pi (x 42–75.4 y 58–76.4); รางสวม Mini360 (x 162–179.4 y 84–95.4)
# Deck_Rear: เสา XL4015 #2 (บอร์ด x 130–191 y 123–160); รูที่ y < 140 ทะลุ Deck_Front ที่ซ้อนอยู่ใต้ (z 50–52) ด้วย หัวจมอยู่ใต้ Deck_Front
# Cover_Front + Camera_Window_Cap: ตัดแท่นกล้องส่วน x ≥ 158 เหนือ ESP32 (เหมือน 178)
# PCA9685 อยู่ที่เดิม (ไม่ย้าย) · power board + โมดูลตัดไฟ ยังไม่ใส่ในแบบ (รอรุ่น)
# ตรวจชนชิ้นใหม่ทุกชิ้น > 1 mm3 = ย้อน timeline ไม่ save
import traceback
TAG = 'deck_v5b_xl4015_v2'
DECK_Z, DECK_TOP = 50.0, 54.0
RAIL_T, RAIL_H, CLR = 2.0, 3.0, 0.2
OLD_BUCKS = [(42.0, 14.0, 43.18, 20.8), (42.0, 42.0, 33.0, 18.0), (42.0, 66.6, 33.0, 18.0), (42.0, 91.2, 17.0, 11.0)]
XL = [('XL4015 #1 (6V motor rail)', 47.0, 16.0, 'F'), ('XL4015 #2 (5V servo rail)', 130.0, 123.0, 'R')]
DOUBLE_Y = 140.0   # Deck_Front ซ้อนใต้ Deck_Rear ถึง y 140 (งาน 183)
XL_L, XL_W, XL_HX, XL_HY, XL_H = 61.0, 37.0, 54.0, 30.0, 15.0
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
def xl_holes(x0, y0):
    cx, cy = x0 + XL_L / 2, y0 + XL_W / 2
    return [(cx + sx * XL_HX / 2, cy + sy * XL_HY / 2) for sx in (-1, 1) for sy in (-1, 1)]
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

if design.attributes.itemByName('autoDrommate', TAG):
    print('ทำไปแล้ว (ข้าม)')
else:
    start = tl.markerPosition
    try:
        fc, fb = find_body('Deck_Front')
        rc, rb = find_body('Deck_Rear')
        for nm, b in (('Deck_Front', fb), ('Deck_Rear', rb)):
            z0 = b.boundingBox.minPoint.z * 10
            print('%s z0 %.1f' % (nm, z0))
            if abs(z0 - DECK_Z) > 0.2:
                raise RuntimeError('ระดับชั้นไม่ตรงที่คาด: ไม่แก้')
        new_tools = []   # (ชื่อ, temp solid) ไว้ตรวจชน
        # ตรวจก่อน: ตรงรู XL4015 ทุกรู (ศูนย์ + รอบ 3.5 mm) พื้นชั้นต้องเต็ม z 50.2–53.8 (ไม่ทับรู/น็อตรอยต่อเดิม)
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
        bad = []
        for (_, x0, y0, _) in XL:
            for (hx, hy) in xl_holes(x0, y0):
                for (dx, dy) in ((0, 0), (3.5, 0), (-3.5, 0), (0, 3.5), (0, -3.5)):
                    L = deck_len(hx + dx, hy + dy)
                    if L < 3.4:
                        bad.append('(%.1f, %.1f) %.1f' % (hx + dx, hy + dy, L))
        if bad:
            raise RuntimeError('พื้นชั้นไม่เต็มตรงรู XL4015 (อาจมีรู/น็อตรอยต่อ): %s' % bad)
        print('พื้นชั้นตรงรู XL4015 เต็มทุกจุด')
        # ---- Deck_Front ----
        v0 = fb.volume * 1000
        # 1) ลบรางเดิม + อุดช่องสายรัดเดิม
        combine(fc, 'Deck_Front', box(39.0, 10.5, DECK_TOP + 0.01, 92.0, 105.5, DECK_TOP + 6.0), FO.CutFeatureOperation, 'v4 buck rails remove')
        fills = []
        for (x0, y0, L, W) in OLD_BUCKS:
            _, sl, _ = rails_and_slots(x0, y0, L, W)
            for s in sl:
                bb = s.boundingBox
                fills.append(box(bb.minPoint.x * 10, -bb.maxPoint.y * 10, DECK_Z, bb.maxPoint.x * 10, -bb.minPoint.y * 10, DECK_TOP))
        combine(fc, 'Deck_Front', union(fills), FO.JoinFeatureOperation, 'v4 tie slots fill')
        # 2) เสา XL4015 #1 บน Deck_Front
        f_pts = xl_holes(XL[0][1], XL[0][2])
        posts = union([cyl(x, y, DECK_TOP - 0.5, DECK_TOP + POST_H, POST_D) for (x, y) in f_pts])
        new_tools.append(('XL4015 #1 posts', tbm.copy(posts)))
        combine(fc, 'Deck_Front', posts, FO.JoinFeatureOperation, 'xl4015 #1 posts')
        combine(fc, 'Deck_Front', bolt_holes(f_pts, M3, CSK_D, CSK_DEP), FO.CutFeatureOperation, 'xl4015 #1 holes')
        # 4) รางสวม Mini360 + MINI560 Pi (หน้าซ้าย)
        r, s, mini360_box = rails_and_slots(*MINI360)
        rr = union(r)
        new_tools.append(('Mini360 rails', tbm.copy(rr)))
        combine(fc, 'Deck_Front', rr, FO.JoinFeatureOperation, 'mini360 rails v5')
        combine(fc, 'Deck_Front', union(s), FO.CutFeatureOperation, 'mini360 tie slots v5')
        r, s, mini560_box = rails_and_slots(*MINI560PI)
        rr = union(r)
        new_tools.append(('MINI560 Pi rails', tbm.copy(rr)))
        combine(fc, 'Deck_Front', rr, FO.JoinFeatureOperation, 'mini560 pi rails v5b')
        combine(fc, 'Deck_Front', union(s), FO.CutFeatureOperation, 'mini560 pi tie slots v5b')
        print('Deck_Front: %.0f → %.0f mm3' % (v0, fc.bRepBodies.itemByName('Deck_Front').volume * 1000))
        # ---- Deck_Rear: 5) เสา XL4015 #2 ----
        v0 = rb.volume * 1000
        r_pts = xl_holes(XL[1][1], XL[1][2])
        posts = union([cyl(x, y, DECK_TOP - 0.5, DECK_TOP + POST_H, POST_D) for (x, y) in r_pts])
        new_tools.append(('XL4015 #2 posts', tbm.copy(posts)))
        combine(rc, 'Deck_Rear', posts, FO.JoinFeatureOperation, 'xl4015 #2 posts')
        thru = union([cyl(x, y, DECK_Z - 1.0, DECK_TOP + POST_H + 1.0, M3) for (x, y) in r_pts])
        combine(rc, 'Deck_Rear', thru, FO.CutFeatureOperation, 'xl4015 #2 holes')
        dbl = [(x, y) for (x, y) in r_pts if y < DOUBLE_Y - 4.0]
        sgl = [(x, y) for (x, y) in r_pts if y >= DOUBLE_Y - 4.0]
        if sgl:   # รูที่ Deck_Rear เต็มความหนา: หัวจมใต้ Deck_Rear
            combine(rc, 'Deck_Rear', union([cone(x, y, DECK_Z - 0.01, DECK_Z + CSK_DEP, CSK_D, M3) for (x, y) in sgl]), FO.CutFeatureOperation, 'xl4015 #2 csk rear')
        if dbl:   # รูที่ซ้อน 2 ชั้น: ทะลุ Deck_Front + หัวจมใต้ Deck_Front
            combine(fc, 'Deck_Front', bolt_holes(dbl, M3, CSK_D, CSK_DEP), FO.CutFeatureOperation, 'xl4015 #2 holes thru front lap')
        print('XL4015 #2 รูซ้อน 2 ชั้น %d รู / ชั้นเดียว %d รู' % (len(dbl), len(sgl)))
        print('Deck_Rear: %.0f → %.0f mm3' % (v0, rc.bRepBodies.itemByName('Deck_Rear').volume * 1000))
        # ---- 6) ตัดแท่นกล้องเหนือ ESP32 ----
        cc, cb = find_body('Cover_Front')
        v0 = cb.volume * 1000
        combine(cc, 'Cover_Front', box(158.0, 12.5, 76.0, 179.0, 42.0, 91.0), FO.CutFeatureOperation, 'camera shelf trim over esp32')
        print('Cover_Front: %.0f → %.0f mm3' % (v0, cc.bRepBodies.itemByName('Cover_Front').volume * 1000))
        try:
            kc, kb = find_body('Camera_Window_Cap')
            v0 = kb.volume * 1000
            combine(kc, 'Camera_Window_Cap', box(158.0, 12.5, 76.0, 170.0, 42.0, 110.0), FO.CutFeatureOperation, 'cap trim over esp32')
            print('Camera_Window_Cap: %.0f → %.0f mm3' % (v0, kc.bRepBodies.itemByName('Camera_Window_Cap').volume * 1000))
        except RuntimeError as e:
            print('ข้ามฝาปิดช่องกล้อง: %s' % e)
        moved = []
        # ---- ชิ้นจำลอง ----
        old = None
        for o in root.occurrences:
            if o.component.name.startswith('Upper deck boards v4'):
                old = o.component
        if old is None:
            raise RuntimeError('ไม่พบ Upper deck boards v4')
        gone = []
        for key in ('XL4005', 'MINI560', 'Mini360'):
            for i in reversed(range(old.bRepBodies.count)):
                b = old.bRepBodies.item(i)
                if b.name.startswith(key):
                    gone.append(b.name)
                    old.features.removeFeatures.add(b)
        print('ลบชิ้นจำลองเดิม:', gone)
        dums = []
        for (nm, x0, y0, _) in XL:
            zb = DECK_TOP + POST_H
            pcb = box(x0, y0, zb, x0 + XL_L, y0 + XL_W, zb + 1.6)
            for (x, y) in xl_holes(x0, y0):
                tbm.booleanOperation(pcb, cyl(x, y, zb - 1, zb + 3, 3.2), DIF)
            dums.append((nm + ' PCB 61x37 [spec tinytronics]', pcb))
            dums.append((nm + ' parts envelope (caps, coil, display) top z+15 [assumed, measure]', box(x0 + 5.0, y0 + 2.0, zb + 1.6, x0 + XL_L - 5.0, y0 + XL_W - 2.0, zb + XL_H)))
            dums.append((nm + ' IN screw terminal 10x8 h10 overhang 2.5 [assumed]', box(x0 - 2.5, y0 + 10.0, zb + 1.6, x0 + 5.5, y0 + 20.0, zb + 11.6)))
            dums.append((nm + ' OUT screw terminal 10x8 h10 overhang 2.5 [assumed]', box(x0 + XL_L - 5.5, y0 + 17.0, zb + 1.6, x0 + XL_L + 2.5, y0 + 27.0, zb + 11.6)))
        a = mini360_box
        dums.append(('Mini360 buck (ESP32) 17x11 [assumed]', box(a[0], a[1], DECK_TOP, a[2], a[3], DECK_TOP + 4.0)))
        a = mini560_box
        dums.append(('MINI560 buck (5V Pi 5) 33x18 [datasheet drawing]', box(a[0], a[1], DECK_TOP, a[2], a[3], DECK_TOP + 5.4)))
        docc = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        docc.component.name = 'Upper deck boards v5b (dummy: XL4015 x2, MINI560 Pi, Mini360)'
        bf = docc.component.features.baseFeatures.add()
        bf.startEdit()
        try:
            for nm, t in dums:
                docc.component.bRepBodies.add(t, bf).name = nm
        finally:
            bf.finishEdit()
        sap = design.appearances.itemByName('AD stand-in (not a made part)')
        for i in range(bf.bodies.count):
            if sap:
                bf.bodies.item(i).appearance = sap
        try:
            docc.isGrounded = True
        except Exception:
            pass
        # ---- ตรวจชน: เสา/รางใหม่ + ชิ้นจำลองใหม่ ----
        checks = [(n, t) for n, t in new_tools] + [(n, tbm.copy(t)) for n, t in dums]
        for o in moved:
            for j in range(o.bRepBodies.count):
                b = o.bRepBodies.item(j)
                if b.isSolid and b.volume * 1000 > 2.0:
                    checks.append(('PCA9685/' + b.name, tbm.copy(b)))
        skip = set(n for n, _ in dums) | {'Deck_Front', 'Deck_Rear'}
        hard = []
        for nm, ta in checks:
            for o in root.allOccurrences:
                if o in moved and nm.startswith('PCA9685/'):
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
        print('ชน: %s' % (hard if hard else 'ไม่มี'))
        if hard:
            raise RuntimeError('ชน: ย้อนกลับ ไม่ save')
        for nm, t in dums:
            pass
        for i in range(docc.component.bRepBodies.count):
            k = docc.component.bRepBodies.item(i).boundingBox
            print('  %-75s x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (docc.component.bRepBodies.item(i).name, k.minPoint.x * 10, k.maxPoint.x * 10, -k.maxPoint.y * 10, -k.minPoint.y * 10, k.minPoint.z * 10, k.maxPoint.z * 10))
        print('รู XL4015 #1:', ['(%.1f, %.1f)' % p for p in f_pts], ' #2:', ['(%.1f, %.1f)' % p for p in r_pts])
        design.attributes.add('autoDrommate', TAG, '1')
        app.activeDocument.save('autoDrommate: upper deck v5b - XL4015 #1 6V front-left, XL4015 #2 5V servo on rear deck, MINI560 Pi front-left, Mini360 behind ESP32, PCA9685 unchanged, camera shelf trimmed over ESP32 (187)')
        print('saved')
    except Exception:
        print(traceback.format_exc())
        try:
            if tl.markerPosition > start:
                tl.markerPosition = start
                tl.deleteAllAfterMarker()
                print('[ย้อน timeline กลับ %d แล้ว ไม่ save]' % start)
        except Exception:
            print('[ย้อนไม่สำเร็จ] ' + traceback.format_exc().splitlines()[-1])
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
