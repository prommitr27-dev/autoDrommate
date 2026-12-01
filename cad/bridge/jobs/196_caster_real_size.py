# งาน 196 (2026-12-01): ล้อประคองให้ตรงของจริง (Joo วัด 2026-12-01)
#   หน้าแปลนทรงข้าวหลามตัด 50 x 31 หนา 1, รู Ø4.0 ห่าง 37.5 (Joo วัดขอบนอก 41.5 / ขอบใน 33.5 → ศูนย์ (41.5+33.5)/2 = 37.5, รู (41.5−33.5)/2 = 4.0), ถ้วย Ø27.5, ผิวยึด→ก้นลูกบอล 20  [จริง]
#   แบบเดิม: CY-15A 50x35x0.8, รูห่าง 40 (M4), ผิวยึด z 11, สูง 21
# บน Floor_B: 1) อุดรู M4 เดิมทั้งหมด (heat-set Ø5.6 หรือ รูทะลุ+ช่อง nyloc ที่ x 105/145) ด้วยการเติมเฉพาะช่องว่างในกล่อง
#             2) เบ้าหน้าแปลนลึกลงจาก z 11 → ผิวยึดใหม่ (= ดิน + 20; ดินอ่านจากก้นลูกบอลเดิม ควรได้ z 10)
#             3) รู heat-set M3 Ø4.0 ลึก 6 ที่ x 106.25/143.75 (ใช้ M3 heat-set แบบเดียวกับครอบล้อ/ถาด; สกรู M3x6 หัวกลม)
#                ไม่ใช้น็อต M3 ใต้พื้น เพราะช่องน็อต (AF 5.7) จะห่างรูถ้วย Ø29 น้อยมาก; รู heat-set Ø4 เหลือผนังถึงรูถ้วย 2.25 mm
#             4) รูถ้วย Ø29 เดิมคงไว้ (ถ้วย 27.5 → เผื่อข้างละ 0.75)
# 5) แทนชิ้นจำลองล้อประคองเดิมด้วยชิ้นใหม่ตามขนาดจริง (ลบ occurrence เดิม)
# ตรวจก่อนแก้ทุกอย่าง; ตรวจชนชิ้นจำลองใหม่ > 1 mm3 = ย้อน timeline ไม่ save
import traceback
TAG = 'caster_real_50x31_m3_p37_5'
CX, CY = 125.0, 230.0
OLD_PITCH, NEW_PITCH = 40.0, 37.5   # [จริง Joo]
CAST_H = 20.0                         # [จริง Joo] ผิวยึด→ก้นลูกบอล
FL_L, FL_W, FL_T = 50.0, 31.0, 1.0    # [จริง Joo]
CUP_D = 27.5                          # [จริง Joo]
CUP_DEPTH = 15.0                      # [สมมติ] ถ้วยลึกจากผิวยึด (ไม่กระทบรูพื้นที่ทะลุอยู่แล้ว)
BALL_D = 15.88                        # [สมมติ] ลูกบอล 5/8"
INS_D, INS_L = 4.0, 6.0               # heat-set M3 รู Ø4.0 (ตาม SHOPPING_LIST) ลึก 6 [สมมติ: เช็กยี่ห้อที่ซื้อ]
OLD_SEAT = 11.0
POCKET = (CX - 25.5, CY - 18.0, CX + 25.5, CY + 18.0)   # เบ้าเดิม 51 x 36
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
def union(lst):
    s = lst[0]
    for t in lst[1:]:
        tbm.booleanOperation(s, t, UNI)
    return s
def vol_int(a, b):
    t = tbm.copy(a)
    tbm.booleanOperation(t, tbm.copy(b), INT)
    return t.volume * 1000
def combine(c, bname, solid, op, label):
    b = c.bRepBodies.itemByName(bname)
    bf = c.features.baseFeatures.add()
    bf.startEdit()
    try:
        c.bRepBodies.add(solid, bf).name = label
    finally:
        bf.finishEdit()
    col = adsk.core.ObjectCollection.create()
    for i in range(bf.bodies.count):   # ใช้ bf.bodies ตรง ๆ (งาน 196 รอบแรก itemByName(label) คืน null)
        col.add(bf.bodies.item(i))
    if col.count == 0:
        raise RuntimeError('base feature ว่าง: ' + label)
    ci = c.features.combineFeatures.createInput(b, col)
    ci.operation = op
    c.features.combineFeatures.add(ci)
def rng(bb):
    return 'x %.1f..%.1f y %.1f..%.1f z %.2f..%.2f' % (bb.minPoint.x * 10, bb.maxPoint.x * 10, -bb.maxPoint.y * 10, -bb.minPoint.y * 10, bb.minPoint.z * 10, bb.maxPoint.z * 10)

print('timeline', tl.markerPosition, '/', tl.count)
ok = False
if design.attributes.itemByName('autoDrommate', TAG):
    print('ทำไปแล้ว (%s) ไม่ทำซ้ำ' % TAG)
elif not design.attributes.itemByName('autoDrommate', 'deck_v5c_xl4015_real_size'):
    print('ยังไม่มีงาน 190 ในแบบ: หยุด (รัน 190 ให้สำเร็จก่อน)')
else:
    start = tl.markerPosition
    try:
        # ---- หา Floor_B ----
        fo = None
        for o in root.allOccurrences:
            if o.component.bRepBodies.itemByName('Floor_B'):
                fo = o
        if fo is None:
            raise RuntimeError('ไม่พบ Floor_B')
        if not fo.transform2.isEqualTo(adsk.core.Matrix3D.create()):
            raise RuntimeError('Floor_B occurrence มี transform ไม่ใช่ identity')
        fc = fo.component
        floor = fc.bRepBodies.itemByName('Floor_B')
        print('Floor_B', rng(floor.boundingBox), '%.1f mm3' % (floor.volume * 1000))
        # ---- หาชิ้นจำลองล้อประคองเดิม → ระดับดิน ----
        co = [o for o in root.occurrences if o.component.name.startswith('Caster_CY-15A')]
        if len(co) != 1:
            raise RuntimeError('ต้องเจอ occurrence Caster_CY-15A 1 อัน เจอ %d' % len(co))
        co = co[0]
        zmin = min(co.bRepBodies.item(j).boundingBox.minPoint.z * 10 for j in range(co.bRepBodies.count))
        for j in range(co.bRepBodies.count):
            print('  ล้อประคองเดิม', co.bRepBodies.item(j).name, rng(co.bRepBodies.item(j).boundingBox))
        ground = zmin
        seat = ground + CAST_H
        print('ดิน (ก้นลูกบอลเดิม) z %.2f → ผิวยึดใหม่ z %.2f' % (ground, seat))
        if not (9.0 <= seat <= OLD_SEAT):
            raise RuntimeError('ผิวยึดใหม่ %.2f อยู่นอกช่วง 9–11 ไม่คาดไว้: หยุด' % seat)
        # ---- ตรวจก่อน: เบ้าเดิมว่าง z 11–15, ใต้เบ้ามีเนื้อ ----
        pk = box(POCKET[0] + 0.5, POCKET[1] + 0.5, OLD_SEAT + 0.2, POCKET[2] - 0.5, POCKET[3] - 0.5, OLD_SEAT + 2.0)
        v = vol_int(pk, floor)
        print('ตรวจ: เนื้อในเบ้าเดิม z 11.2–13 = %.1f mm3 (ควร ~0)' % v)
        if v > 5.0:
            raise RuntimeError('เบ้าเดิมไม่อยู่ตรงที่คาด: หยุด')
        # ช่องว่างในกล่องอุดรูเดิม (นอกรูถ้วย Ø29)
        fills = []
        for sx in (-1, 1):
            x0, x1 = (CX - 25.0, CX - 15.0) if sx < 0 else (CX + 15.0, CX + 25.0)
            bx = box(x0, CY - 6.0, 0.0, x1, CY + 6.0, seat)
            void = tbm.copy(bx)
            tbm.booleanOperation(void, tbm.copy(floor), DIF)
            vv = void.volume * 1000
            print('ตรวจ: ช่องว่างรู M4 เดิม ด้าน %s = %.1f mm3' % ('ซ้าย' if sx < 0 else 'ขวา', vv))
            for i in range(void.lumps.count):
                print('     lump', rng(void.lumps.item(i).boundingBox))
            if not (50.0 <= vv <= 500.0):
                raise RuntimeError('ช่องว่างรูเดิมไม่ตรงที่คาด (50–500): หยุด')
            fills.append(void)
        # ---- 1) อุดรูเดิม ----
        for k, fl in enumerate(fills):   # อุดทีละข้าง ทีละก้อน
            for i in range(fl.lumps.count):
                print('  อุดข้าง %d ก้อน %d' % (k, i))
            combine(fc, 'Floor_B', fl, FO.JoinFeatureOperation, 'fill old caster M4 hole %d' % k)
        v_after = fc.bRepBodies.itemByName('Floor_B').volume * 1000
        print('Floor_B หลังอุด %.1f mm3' % v_after)
        # ---- 2) เบ้าหน้าแปลนลึกลงถึงผิวยึดใหม่ ----
        if seat < OLD_SEAT - 0.01:
            combine(fc, 'Floor_B', box(POCKET[0], POCKET[1], seat, POCKET[2], POCKET[3], OLD_SEAT + 0.01), FO.CutFeatureOperation, 'caster seat down to z%.1f' % seat)
        # ---- 3) รู heat-set M3 ----
        holes = [(CX - NEW_PITCH / 2, CY), (CX + NEW_PITCH / 2, CY)]
        for (x, y) in holes:
            v = vol_int(cyl(x, y, seat - INS_L, seat, INS_D), fc.bRepBodies.itemByName('Floor_B'))
            full = 3.14159 * (INS_D / 2) ** 2 * INS_L
            print('ตรวจ: เนื้อที่รู heat-set (%.2f,%.0f) = %.1f / %.1f mm3' % (x, y, v, full))
            if v < 0.97 * full:
                raise RuntimeError('ตำแหน่งรู heat-set ใหม่มีช่องว่างอยู่แล้ว: หยุด')
        combine(fc, 'Floor_B', union([cyl(x, y, seat - INS_L, seat + 0.1, INS_D) for (x, y) in holes]), FO.CutFeatureOperation, 'caster M3 heat-set holes p37.5')
        # ---- 4) ตรวจรูถ้วยยังพอ ----
        v = vol_int(cyl(CX, CY, ground, seat, CUP_D + 0.4), fc.bRepBodies.itemByName('Floor_B'))
        print('ตรวจ: เนื้อชนถ้วย Ø%.1f(+0.4) = %.1f mm3 (ควร 0)' % (CUP_D, v))
        if v > 1.0:
            raise RuntimeError('รูถ้วยแคบไป: หยุด')
        # ---- 5) ชิ้นจำลองใหม่ ----
        old_cname = co.component.name   # ลบชิ้นเดิมหลังตรวจชนผ่าน (ถ้าล้ม ย้อน timeline ได้ครบ)
        occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        dc = occ.component
        dc.name = 'Caster ball 50x31 p37.5 (measured Joo)'
        hx = FL_L / 2
        flange = union([box(CX - 10.0, CY - FL_W / 2, seat, CX + 10.0, CY + FL_W / 2, seat + FL_T),
                        box(CX - hx, CY - 6.0, seat, CX + hx, CY + 6.0, seat + FL_T),
                        box(CX - 17.5, CY - 11.0, seat, CX + 17.5, CY + 11.0, seat + FL_T)])
        for (x, y) in holes:
            tbm.booleanOperation(flange, cyl(x, y, seat - 1, seat + 2, 4.0), DIF)
        dums = [('caster flange 50x31x1 diamond approx [measured Joo]', flange),
                ('caster cup D27.5 [measured Joo, depth assumed]', cyl(CX, CY, seat - CUP_DEPTH, seat, CUP_D)),
                ('caster ball D15.88 [assumed] bottom = ground', tbm.createSphere(M(CX, CY, ground + BALL_D / 2), BALL_D / 20.0))]
        for (x, y) in holes:
            dums.append(('M3x6 pan head bolt caster @(%.2f,%.0f)' % (x, y), union([cyl(x, y, seat + FL_T, seat + FL_T + 1.8, 5.5), cyl(x, y, seat + FL_T - 6.0, seat + FL_T, 2.9)])))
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
        try:
            occ.isGrounded = True
        except Exception:
            pass
        # ---- ตรวจชน ----
        hard = []
        for nm, ta in dums:
            for o in root.allOccurrences:
                top = o
                while top.assemblyContext:
                    top = top.assemblyContext
                if o.component == dc or top.component.name == old_cname:
                    continue
                for j in range(o.bRepBodies.count):
                    ob = o.bRepBodies.item(j)
                    if not ob.isSolid or not ta.boundingBox.intersects(ob.boundingBox):
                        continue
                    v = vol_int(ta, ob)
                    if v > 1.0:
                        hard.append('%s x %s/%s: %.1f mm3' % (nm, o.component.name, ob.name, v))
        print('ชน: %s' % (hard if hard else 'ไม่มี'))
        if hard:
            raise RuntimeError('ชน: ย้อนกลับ ไม่ save')
        for i in range(dc.bRepBodies.count):
            print('  %-55s %s' % (dc.bRepBodies.item(i).name, rng(dc.bRepBodies.item(i).boundingBox)))
        print('Floor_B หลังแก้ %.1f mm3' % (fc.bRepBodies.itemByName('Floor_B').volume * 1000))
        rf = root.features.removeFeatures.add(co)   # เอาล้อประคองจำลองเดิมออก (เป็น feature ใน timeline)
        print('เอาชิ้นจำลองเดิมออก:', old_cname, rf is not None)
        design.attributes.add('autoDrommate', TAG, '1')
        app.activeDocument.save('autoDrommate: caster real size 50x31x1, holes 37.5 M3 heat-set, seat z%.1f (Joo measured) (196)' % seat)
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
    vp = app.activeViewport
    for tag, tgt, eye, up in (('bottom', (125, 230, 5), (125, 230, -250), (0, -1, 0)),
                              ('iso_under', (125, 230, 5), (230, 330, -120), (0, 0, 1))):
        cam = vp.camera
        cam.target = M(*tgt)
        cam.eye = M(*eye)
        cam.upVector = V(*up)
        cam.isFitView = False
        vp.camera = cam
        vp.refresh()
        adsk.doEvents()
        vp.saveAsImageFile(RESULT_PREFIX + '_%s.png' % tag, 1600, 1000)
else:
    print('ไม่ถ่ายภาพ (ไม่ได้แก้แบบ)')
