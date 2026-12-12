# งาน 232 (2026-12-12): แก้แบบให้ตรงมอเตอร์แปรง N20 6 V 300 rpm ของจริง + คืนชื่อสกรู ESP32
# ของจริง [จริง Joo 2026-12-12]: ตัว+เกียร์ หน้าตัด 11 (y) x 9.5 (z) ยาว ~25 (รวมแกน 35), แกน D Ø2 ฝั่งตัด ~1.5, แกนยื่น 10
# แบบเดิม: อุโมงค์ใน Brush_Motor_Holder_N20 12.4 x 10.2 (ศูนย์ y30 z10), dummy N20 body 12x10 x204–230, แกน D3,
#          Brush_Adapter Ø5 x192–202 รู Ø3.2 x194–202
# แก้:
#  1) อุโมงค์ → 11.4 x 9.9 (เผื่อข้างละ 0.2) ศูนย์เดิม: เติมเนื้อเฉพาะช่วง x ที่อุโมงค์เดิมว่างจริง (สแกนทีละ 1 mm, x 204.5–228)
#     ปลายนอก/ร่องสายเดิมไม่แตะ
#  2) Brush_Adapter: อุดรู Ø3.2 แล้วเจาะรู D2.2 / ฝั่งตัด 1.7 (ระยะ flat จากแกน 0.6, flat หัน +z) ลึก 8 [เผื่อ 0.1–0.2, ต้องพิมพ์ลอง]
#  3) dummy: N20 body 11 x 9.5 x 204–229, แกน D2 x 194–204 (ชื่อบอกขนาดจริง)
#  4) dummy สกรู ESP32 ใต้ชั้นบน: 229 เปลี่ยนชื่อเป็น M3x8 → คืนเป็น M3x6 (ของจริงใช้ M3x6 ทั้งบน/ล่าง, SHOPPING_LIST F)
# ชน = ย้อน timeline ไม่ save
import traceback
TAG = 'n20_real_size_232'
NEED = 'fasteners_match_cart_229'
CY, CZ = 30.0, 10.0
OLD_W, OLD_H = 12.4, 10.2
NEW_W, NEW_H = 11.4, 9.9
X_FILL = (204.5, 228.0)
BODY_X = (204.0, 229.0)
SHAFT_X = (194.0, 204.0)
BORE_X = (194.0, 202.0)
D_BORE, FLAT_OFF = 2.2, 0.6

design = adsk.fusion.Design.cast(app.activeProduct)
if design is None:
    raise RuntimeError('เอกสารยังโหลดไม่เสร็จ (design = None)')
root = design.rootComponent
tl = design.timeline
tbm = adsk.fusion.TemporaryBRepManager.get()
FO = adsk.fusion.FeatureOperations
INT = adsk.fusion.BooleanTypes.IntersectionBooleanType
DIFF = adsk.fusion.BooleanTypes.DifferenceBooleanType
M = lambda x, y, z: adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)
V = adsk.core.Vector3D.create


def box(x0, y0, z0, x1, y1, z1):
    return tbm.createBox(adsk.core.OrientedBoundingBox3D.create(
        M((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), V(1, 0, 0), V(0, 1, 0),
        abs(x1 - x0) / 10.0, abs(y1 - y0) / 10.0, abs(z1 - z0) / 10.0))


def xcyl(x0, x1, y, z, d):
    return tbm.createCylinderOrCone(M(x0, y, z), d / 20.0, M(x1, y, z), d / 20.0)


def d_shaft(x0, x1, d, flat_off):
    c = xcyl(x0, x1, CY, CZ, d)
    tbm.booleanOperation(c, box(min(x0, x1) - 1, CY - d, CZ - d, max(x0, x1) + 1, CY + d, CZ + flat_off), INT)
    return c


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


ok = False
print('version', app.activeDocument.dataFile.versionNumber)
if design.attributes.itemByName('autoDrommate', TAG):
    print('ทำไปแล้ว (ข้าม)')
elif not design.attributes.itemByName('autoDrommate', NEED):
    print('ไม่พบงาน 229 ในแบบนี้ ไม่แก้')
else:
    start = tl.markerPosition
    try:
        hc, hb = find_body('Brush_Motor_Holder_N20')
        ac, ab = find_body('Brush_Adapter')
        h0, a0 = hb.volume * 1000, ab.volume * 1000
        print('Brush_Motor_Holder_N20 %s %.1f mm3' % (rng(hb.boundingBox), h0))
        print('Brush_Adapter %s %.1f mm3' % (rng(ab.boundingBox), a0))
        # รอบแรก (17:48) ล้มแล้วย้อน timeline → ตรวจว่าแบบกลับเป็นเหมือนเดิมจริง (ค่าจากรอบแรก)
        if abs(h0 - 4583.6) > 1.0 or abs(a0 - 138.4) > 0.5:
            raise RuntimeError('ปริมาตรไม่ตรงกับ v110 เดิม (holder 4583.6, adapter 138.4) — แบบอาจไม่ใช่สถานะเดิม')

        # ---------- 1) อุโมงค์: สแกนว่าง/เต็มทีละ 1 mm
        old_sec = OLD_W * OLD_H
        empty = []
        x = X_FILL[0]
        while x < X_FILL[1] - 0.01:
            v = vol_in(box(x, CY - OLD_W / 2 + 0.05, CZ - OLD_H / 2 + 0.05, x + 1.0, CY + OLD_W / 2 - 0.05, CZ + OLD_H / 2 - 0.05), hb)
            empty.append((x, v))
            x += 1.0
        print('เนื้อในหน้าตัดอุโมงค์เดิม ต่อ 1 mm:', ' '.join('%.0f:%.1f' % (x, v) for x, v in empty))
        xs = [x for x, v in empty if v < 2.0]   # รอบแรก x 224–228 มีเนื้อ 0.2–0.6 mm3/mm (ครีบเล็ก) = ยังเป็นอุโมงค์
        if not xs:
            raise RuntimeError('ไม่พบอุโมงค์เดิมที่ y%.0f z%.0f' % (CY, CZ))
        # ใช้ช่วงต่อเนื่องที่ยาวที่สุด
        runs, cur = [], [xs[0]]
        for x in xs[1:]:
            if abs(x - cur[-1] - 1.0) < 0.01:
                cur.append(x)
            else:
                runs.append(cur)
                cur = [x]
        runs.append(cur)
        run = max(runs, key=len)
        fx0, fx1 = run[0], run[-1] + 1.0
        print('เติมอุโมงค์ช่วง x %.1f–%.1f (%d mm)' % (fx0, fx1, len(run)))
        if fx1 - fx0 < 18:
            raise RuntimeError('ช่วงอุโมงค์ว่างสั้นผิดคาด')
        shell = box(fx0, CY - OLD_W / 2 - 0.02, CZ - OLD_H / 2 - 0.02, fx1, CY + OLD_W / 2 + 0.02, CZ + OLD_H / 2 + 0.02)
        tbm.booleanOperation(shell, box(fx0 - 1, CY - NEW_W / 2, CZ - NEW_H / 2, fx1 + 1, CY + NEW_W / 2, CZ + NEW_H / 2), DIFF)
        combine(hc, 'Brush_Motor_Holder_N20', shell, FO.JoinFeatureOperation, 'N20 tunnel shrink to 11.4x9.9 (232)')
        hb = hc.bRepBodies.itemByName('Brush_Motor_Holder_N20')
        print('Holder %.1f -> %.1f mm3, lumps %d' % (h0, hb.volume * 1000, hb.lumps.count))
        left = vol_in(box(fx0 + 0.5, CY - NEW_W / 2 + 0.05, CZ - NEW_H / 2 + 0.05, fx1 - 0.5, CY + NEW_W / 2 - 0.05, CZ + NEW_H / 2 - 0.05), hb)
        wall = vol_in(box(fx0 + 0.5, CY - NEW_W / 2 - 0.4, CZ - NEW_H / 2 - 0.4, fx1 - 0.5, CY - NEW_W / 2 - 0.1, CZ + NEW_H / 2 + 0.4), hb)
        print('  อุโมงค์ใหม่ว่าง (เนื้อข้างใน %.2f mm3 ควร ~0), ผนังใหม่ฝั่ง -y มีเนื้อ %.1f mm3 (ควร > 0)' % (left, wall))
        if left > 0.5 or wall < 1:
            raise RuntimeError('อุโมงค์ใหม่ไม่ถูกต้อง')

        # ---------- 2) Brush_Adapter: อุดรู Ø3.2 แล้วเจาะ D2.2/1.7
        b_old = vol_in(xcyl(BORE_X[0] + 0.3, BORE_X[1] - 0.3, CY, CZ, 3.0), ab)
        print('รูเดิมใน adapter: เนื้อ %.2f mm3 ใน Ø3.0 ยาว 7.4 (52 mm3) — รูเดิมเป็นรู D3 มีเนื้อส่วน flat (รอบแรก 4.15)' % b_old)
        if b_old > 10.0:
            raise RuntimeError('ไม่พบรู Ø3.2 เดิมใน Brush_Adapter')
        combine(ac, 'Brush_Adapter', xcyl(BORE_X[0] - 0.01, BORE_X[1] + 0.01, CY, CZ, 3.4), FO.JoinFeatureOperation, 'adapter bore fill (232)')
        combine(ac, 'Brush_Adapter', d_shaft(BORE_X[0], BORE_X[1] + 1.0, D_BORE, FLAT_OFF), FO.CutFeatureOperation, 'adapter D-bore 2.2/flat 1.7 (232)')
        ab = ac.bRepBodies.itemByName('Brush_Adapter')
        print('Adapter %.1f -> %.1f mm3, lumps %d; เนื้อในรู D ใหม่ %.3f (ควร ~0), เนื้อเหนือ flat %.2f (ควร > 0)' % (
            a0, ab.volume * 1000, ab.lumps.count,
            vol_in(d_shaft(BORE_X[0] + 0.3, BORE_X[1] - 0.3, D_BORE - 0.1, FLAT_OFF - 0.05), ab),
            vol_in(box(BORE_X[0] + 0.5, CY - 0.5, CZ + FLAT_OFF + 0.05, BORE_X[1] - 0.5, CY + 0.5, CZ + 1.0), ab)))

        # ---------- 3) dummy N20
        nc = find_comp('Brush D40x150 + N20')
        old = [nc.bRepBodies.item(i) for i in range(nc.bRepBodies.count)
               if nc.bRepBodies.item(i).name in ('N20 body', 'N20 shaft D3')]
        print('dummy N20 เดิม', [b.name for b in old])
        if len(old) != 2:
            raise RuntimeError('dummy N20 เดิมต้องมี 2 ชิ้น (N20 body, N20 shaft D3)')
        for b in old:
            nc.features.removeFeatures.add(b)
        nd = [('N20 body 11x9.5 L25 [measured Joo 2026-12-12]', box(BODY_X[0], CY - 5.5, CZ - 4.75, BODY_X[1], CY + 5.5, CZ + 4.75)),
              ('N20 shaft D2 flat 1.5 L10 [measured Joo 2026-12-12]', d_shaft(SHAFT_X[0], SHAFT_X[1], 2.0, 0.5))]
        add_dummies(nc, nd)

        # ---------- 4) ชื่อสกรู ESP32
        n = 0
        for o in root.allOccurrences:
            for j in range(o.component.bRepBodies.count):
                b = o.component.bRepBodies.item(j)
                if b.name.startswith('M3x8 button head (thread 4 into standoff)'):
                    b.name = b.name.replace('M3x8 button head (thread 4 into standoff)', 'M3x6 pan head', 1)
                    n += 1
        print('คืนชื่อ dummy ESP32 เป็น M3x6:', n)

        # ---------- ตรวจชน
        def skip(o, ob):
            return o.component == nc or ob.name in ('Brush_Motor_Holder_N20', 'Brush_Adapter')
        hard = []
        for nm, t in nd:
            h, s = clashes(t, skip)
            hard += ['%s x %s' % (nm[:30], c) for c in h]
            if s:
                print('  %s ชนสาย: %s' % (nm[:30], s))
        # ตัวมอเตอร์ต้องไม่ชน holder ใหม่ / แกนต้องไม่ชน adapter ใหม่ (ยกเว้นส่วนที่สวมในรู = ต้องว่าง)
        mh = vol_in(nd[0][1], hc.bRepBodies.itemByName('Brush_Motor_Holder_N20'))
        sa = vol_in(nd[1][1], ac.bRepBodies.itemByName('Brush_Adapter'))
        print('N20 body x holder %.2f mm3 (ครีบเล็กท้ายอุโมงค์ ≤ 3 ยอมได้), shaft x adapter %.2f mm3 (ควร ~0)' % (mh, sa))
        if mh > 3.0 or sa > 0.5:
            hard.append('N20 dummy ชน holder/adapter ใหม่')
        print('ชน: %s' % (hard if hard else 'ไม่มี'))
        if hard:
            raise RuntimeError('ชน: ย้อนกลับ ไม่ save')

        design.attributes.add('autoDrommate', TAG, '1')
        app.activeDocument.save('autoDrommate: N20 real size 11x9.5 D2 shaft - tunnel 11.4x9.9, adapter D-bore 2.2/1.7, ESP32 dummy back to M3x6 (232)')
        adsk.doEvents()
        print('saved (อ่านเลขเวอร์ชันหลังเซฟ)', app.activeDocument.dataFile.versionNumber)
        ok = True
    except Exception:
        print('[ERROR]\n' + traceback.format_exc())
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
    cam.target = M(212, 30, 10)
    cam.eye = M(240, -20, 60)
    cam.upVector = V(0, 0, 1)
    cam.isFitView = False
    cam.viewExtents = 6.0
    vp.camera = cam
    vp.refresh()
    adsk.doEvents()
    vp.saveAsImageFile(RESULT_PREFIX + '_n20.png', 1600, 1000)
    print('ภาพ n20')
except Exception:
    print('[image failed]\n' + traceback.format_exc())
