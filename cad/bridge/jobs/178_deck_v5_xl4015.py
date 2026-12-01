# งาน 178 (2026-12-01): ผังชั้นบน v5 — เปลี่ยน XL4005 + MINI560 servo เป็น XL4015 x2 (Joo: "ใช้อันนี้แทน 6 โวลต์กับตัวเซอร์โวใช้ 2 ตัว", ยืนยัน "1.ถูก 2.จัดมา")
# อ้างอิง engineering_project/25_CONNECTOR_CLEARANCE_2026-12-01.md + layout/layout_upper_v5_xl4015.png
# XL4015 มีจอ (HW-316E): PCB 61 x 37, รู Ø3.2 [สเปก tinytronics XL4015SEGMENT]; ระยะรู 54 x 30 และสูงรวม 18 [สมมติ ต้องวัดก่อนพิมพ์]
# ทำบน Deck_Front:
#   1) ลบรางสวม buck v4 ทั้ง 4 ชุด (ตัดเนื้อเหนือผิวชั้น x 39–92 y 10.5–105.5) + อุดช่องสายรัดเดิม
#   2) เสา XL4015 Ø7 สูง 5 x4 ต่อบอร์ด รู Ø3.2 + หัวจม Ø6.5 ลึก 1.8 จากใต้ชั้น (M3x14 หัวจม + น็อตบนบอร์ด)
#        #1 6V มอเตอร์ บอร์ด x 50–111 y 13–50 ; #2 5V เซอร์โว บอร์ด x 50–111 y 56–93
#   3) PCA9685 เลื่อน +13 ใน x (ศูนย์ (125,68) → (138,68)): ตัดเสาเดิม ทำเสาใหม่ (แบบเดียวกับงาน 137) ย้ายโมเดลผู้ขาย + ชิ้นจำลอง
#   4) รางสวม Mini360 ใหม่ ช่องใน x 162–179.4 y 84–95.4 (หลัง ESP32) + ช่องสายรัด
# ทำบน Deck_Rear: 5) รางสวม MINI560 (Pi) ใหม่ ช่องใน x 131–164.4 y 141–159.4 (หน้า Pi, พ้นสมอสาย T3 x ≤ 129)
# ทำบน Cover_Front + Camera_Window_Cap: 6) ตัดแท่นกล้องส่วน x ≥ 158 (เหนือ ESP32) กล่อง x 158–179 y 12.5–42 z 76–91 / ฝาปิดช่อง z 76–110
#   (เก็บน็อตฝาปิดช่องกล้องที่ x 152–158 ไว้)
# ชิ้นจำลอง: ลบ XL4005 / MINI560 x2 / Mini360 ใน "Upper deck boards v4" แล้วสร้างใหม่ใน "Upper deck boards v5 (dummy ...)"
# ตรวจชนชิ้นใหม่ทุกชิ้น > 1 mm3 = ย้อน timeline ไม่ save
import traceback
TAG = 'deck_v5_xl4015_v1'
DECK_Z, DECK_TOP = 50.0, 54.0
RAIL_T, RAIL_H, CLR = 2.0, 3.0, 0.2
OLD_BUCKS = [(42.0, 14.0, 43.18, 20.8), (42.0, 42.0, 33.0, 18.0), (42.0, 66.6, 33.0, 18.0), (42.0, 91.2, 17.0, 11.0)]
XL = [('XL4015 #1 (6V motor rail)', 50.0, 13.0), ('XL4015 #2 (5V servo rail)', 50.0, 56.0)]
XL_L, XL_W, XL_HX, XL_HY, XL_H = 61.0, 37.0, 54.0, 30.0, 18.0
POST_D, POST_H, M3, CSK_D, CSK_DEP = 7.0, 5.0, 3.2, 6.5, 1.8
PCA_OLD, PCA_NEW = (125.0, 68.0), (138.0, 68.0)
MINI360 = (162.0, 84.0, 17.0, 11.0)
MINI560PI = (131.0, 141.0, 33.0, 18.0)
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
    rails = [box(xa, ya - RAIL_T, xb, ya, DECK_TOP - 0.3, DECK_TOP + RAIL_H), box(xa, yb, xb, yb + RAIL_T, DECK_TOP - 0.3, DECK_TOP + RAIL_H)]
    slots = [box(xm - 2.5, ya - RAIL_T - 0.25, xm + 2.5, ya + 0.25, DECK_Z - 1, DECK_TOP + RAIL_H + 1),
             box(xm - 2.5, yb - 0.25, xm + 2.5, yb + RAIL_T + 0.25, DECK_Z - 1, DECK_TOP + RAIL_H + 1)]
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
        # 3a) ตัดเสา PCA9685 เดิม
        combine(fc, 'Deck_Front', union([cyl(x, y, DECK_TOP + 0.01, DECK_TOP + POST_H + 1.0, 6.6) for (x, y) in pca_holes(*PCA_OLD)]), FO.CutFeatureOperation, 'old pca posts cut')
        # 2) เสา XL4015
        xl_pts = []
        for (_, x0, y0) in XL:
            xl_pts += xl_holes(x0, y0)
        posts = union([cyl(x, y, DECK_TOP - 0.5, DECK_TOP + POST_H, POST_D) for (x, y) in xl_pts])
        new_tools.append(('XL4015 posts', tbm.copy(posts)))
        combine(fc, 'Deck_Front', posts, FO.JoinFeatureOperation, 'xl4015 posts')
        combine(fc, 'Deck_Front', bolt_holes(xl_pts, M3, CSK_D, CSK_DEP), FO.CutFeatureOperation, 'xl4015 holes')
        # 3b) เสา PCA9685 ใหม่ (Ø6 สูง 5, รู Ø2.7 หัวจม Ø5.2 ลึก 1.25 ตามงาน 137)
        pn = pca_holes(*PCA_NEW)
        pposts = union([cyl(x, y, DECK_TOP - 0.5, DECK_TOP + POST_H, 6.0) for (x, y) in pn])
        new_tools.append(('PCA9685 posts', tbm.copy(pposts)))
        combine(fc, 'Deck_Front', pposts, FO.JoinFeatureOperation, 'pca posts v5')
        combine(fc, 'Deck_Front', bolt_holes(pn, 2.7, 5.2, 1.25), FO.CutFeatureOperation, 'pca holes v5')
        # 4) รางสวม Mini360
        r, s, mini360_box = rails_and_slots(*MINI360)
        rr = union(r)
        new_tools.append(('Mini360 rails', tbm.copy(rr)))
        combine(fc, 'Deck_Front', rr, FO.JoinFeatureOperation, 'mini360 rails v5')
        combine(fc, 'Deck_Front', union(s), FO.CutFeatureOperation, 'mini360 tie slots v5')
        print('Deck_Front: %.0f → %.0f mm3' % (v0, fc.bRepBodies.itemByName('Deck_Front').volume * 1000))
        # ---- Deck_Rear: 5) รางสวม MINI560 (Pi) ----
        v0 = rb.volume * 1000
        r, s, mini560_box = rails_and_slots(*MINI560PI)
        rr = union(r)
        new_tools.append(('MINI560 Pi rails', tbm.copy(rr)))
        combine(rc, 'Deck_Rear', rr, FO.JoinFeatureOperation, 'mini560 pi rails v5')
        combine(rc, 'Deck_Rear', union(s), FO.CutFeatureOperation, 'mini560 pi tie slots v5')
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
        # ---- ย้าย PCA9685 (โมเดลผู้ขาย + ชิ้นจำลอง) ----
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
                try:
                    o.isGrounded = True
                except Exception:
                    pass
                moved.append(o)
                print('ย้าย %s +%.1f mm x' % (o.component.name, dx * 10))
        if not moved:
            raise RuntimeError('ไม่พบ PCA9685 ให้ย้าย')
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
        for (nm, x0, y0) in XL:
            zb = DECK_TOP + POST_H
            pcb = box(x0, y0, zb, x0 + XL_L, y0 + XL_W, zb + 1.6)
            for (x, y) in xl_holes(x0, y0):
                tbm.booleanOperation(pcb, cyl(x, y, zb - 1, zb + 3, 3.2), DIF)
            dums.append((nm + ' PCB 61x37 [spec tinytronics]', pcb))
            dums.append((nm + ' parts envelope (caps, coil, display) top z+18 [assumed]', box(x0 + 5.0, y0 + 2.0, zb + 1.6, x0 + XL_L - 5.0, y0 + XL_W - 2.0, zb + XL_H)))
            dums.append((nm + ' IN screw terminal 10x8 h10 overhang 2.5 [assumed]', box(x0 - 2.5, y0 + 10.0, zb + 1.6, x0 + 5.5, y0 + 20.0, zb + 11.6)))
            dums.append((nm + ' OUT screw terminal 10x8 h10 overhang 2.5 [assumed]', box(x0 + XL_L - 5.5, y0 + 17.0, zb + 1.6, x0 + XL_L + 2.5, y0 + 27.0, zb + 11.6)))
        a = mini360_box
        dums.append(('Mini360 buck (ESP32) 17x11 [assumed]', box(a[0], a[1], DECK_TOP, a[2], a[3], DECK_TOP + 4.0)))
        a = mini560_box
        dums.append(('MINI560 buck (5V Pi 5) 33x18 [datasheet drawing]', box(a[0], a[1], DECK_TOP, a[2], a[3], DECK_TOP + 5.4)))
        docc = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        docc.component.name = 'Upper deck boards v5 (dummy: XL4015 x2, MINI560 Pi, Mini360)'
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
        # ---- ตรวจชน: เสา/รางใหม่ + ชิ้นจำลองใหม่ + PCA9685 ที่ย้าย ----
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
        # PCA9685 ที่ย้ายต้องไม่ชนชั้นบน ยกเว้นเสา/รูของตัวเอง: ตรวจเฉพาะบอร์ดกับ Deck_Front
        for o in moved:
            for j in range(o.bRepBodies.count):
                b = o.bRepBodies.item(j)
                if 'board' in b.name.lower() or b.name == 'Body1':
                    t2 = tbm.copy(b)
                    tbm.booleanOperation(t2, tbm.copy(fc.bRepBodies.itemByName('Deck_Front')), INT)
                    if t2.volume * 1000 > 1.0:
                        hard.append('PCA9685 board x Deck_Front: %.1f mm3' % (t2.volume * 1000))
        print('ชน: %s' % (hard if hard else 'ไม่มี'))
        if hard:
            raise RuntimeError('ชน: ย้อนกลับ ไม่ save')
        for nm, t in dums:
            pass
        for i in range(docc.component.bRepBodies.count):
            k = docc.component.bRepBodies.item(i).boundingBox
            print('  %-75s x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (docc.component.bRepBodies.item(i).name, k.minPoint.x * 10, k.maxPoint.x * 10, -k.maxPoint.y * 10, -k.minPoint.y * 10, k.minPoint.z * 10, k.maxPoint.z * 10))
        print('รู XL4015:', ['(%.1f, %.1f)' % p for p in xl_pts])
        print('รู PCA9685 ใหม่:', ['(%.2f, %.2f)' % p for p in pn])
        design.attributes.add('autoDrommate', TAG, '1')
        app.activeDocument.save('autoDrommate: upper deck v5 - XL4015 x2 (6V motor, 5V servo), PCA9685 +13x, Mini360 behind ESP32, MINI560 Pi on rear deck, camera shelf trimmed over ESP32 (178)')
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
                              ('iso_front', (110, 60, 62), (260, -100, 230), (0, 0, 1))):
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
