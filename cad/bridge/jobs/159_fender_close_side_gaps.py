# งาน 159 (2026-11-26): ปิดช่องข้างซุ้มล้อทั้งสองฝั่ง (Joo ส่งรูป: "ปิดช่องด้านข้างทั้งสองฝั่งด้วยได้ไหม")
# หลังงาน 158 ระหว่างแผ่นปิดข้าง (x ≤ 0.4) กับตัวหุ่น (กระโปรง x 22.6) ใต้ปลายซุ้ม (z < ~55) ยังเปิดอยู่ทั้งหน้าและหลังล้อ
# เพิ่ม: ผนังโค้ง R43.6–47 (เท่าแถบเชื่อมงาน 158) ศูนย์ (y 110, z 24) ต่อจาก x 4 ถึง 22.3 (ซ้าย) / 246 ถึง 227.7 (ขวา) เฉพาะ z ≥ 24
#   → ครอบครึ่งบนของล้อเป็นอุโมงค์ ห่างยาง (R34) ≥ 9.6; ห่างกระโปรง 0.3; ถอดซุ้มดึงออกทางข้างได้เหมือนเดิม (รัศมีในโตกว่าล้อ)
#   พิมพ์ตะแคง แผ่นข้างลงเตียง ผนังโค้งตั้งขึ้นตรง ไม่ต้อง support
import traceback
TAG = 'fender_close_side_gaps_v1'
YC, ZC, RO, RB = 110.0, 24.0, 47.0, 43.6
SIDES = [('Fender_L', 3.5, 22.3), ('Fender_R', 246.5, 227.7)]
design = adsk.fusion.Design.cast(app.activeProduct)
if design is None:
    raise RuntimeError('ยังไม่ได้เปิดแบบหุ่น')
root = design.rootComponent
tl = design.timeline
tbm = adsk.fusion.TemporaryBRepManager.get()
UNI = adsk.fusion.BooleanTypes.UnionBooleanType
DIF = adsk.fusion.BooleanTypes.DifferenceBooleanType
INT = adsk.fusion.BooleanTypes.IntersectionBooleanType
M = lambda x, y, z: adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)
def box(x0, y0, z0, x1, y1, z1):
    return tbm.createBox(adsk.core.OrientedBoundingBox3D.create(
        M((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), adsk.core.Vector3D.create(1, 0, 0), adsk.core.Vector3D.create(0, 1, 0),
        abs(x1 - x0) / 10.0, abs(y1 - y0) / 10.0, abs(z1 - z0) / 10.0))
def xcyl(x0, x1, r):
    return tbm.createCylinderOrCone(M(x0, YC, ZC), r / 10.0, M(x1, YC, ZC), r / 10.0)
def mm_bb(bb):
    return 'x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (bb.minPoint.x * 10, bb.maxPoint.x * 10, -bb.maxPoint.y * 10, -bb.minPoint.y * 10, bb.minPoint.z * 10, bb.maxPoint.z * 10)
if not design.attributes.itemByName('autoDrommate', 'fender_side_half_cover_v1'):
    raise RuntimeError('ยังไม่มีงาน 158 ในแบบ: ไม่ทำ')
if design.attributes.itemByName('autoDrommate', TAG):
    print('ทำไปแล้ว (ข้าม)')
else:
    start = tl.markerPosition
    try:
        newbodies = []
        for (bn, xa, xb) in SIDES:
            occ = c = b = None
            for o in root.allOccurrences:
                bb_ = o.component.bRepBodies.itemByName(bn)
                if bb_:
                    occ, c, b = o, o.component, bb_
            if b is None:
                raise RuntimeError('ไม่พบ ' + bn)
            x0, x1 = min(xa, xb), max(xa, xb)
            band = xcyl(x0, x1, RO)
            tbm.booleanOperation(band, xcyl(x0 - 1, x1 + 1, RB), DIF)
            tbm.booleanOperation(band, box(x0 - 1, YC - RO - 1, ZC, x1 + 1, YC + RO + 1, ZC + RO + 1), INT)
            t = tbm.copy(b)
            v0 = b.volume * 1000
            if not tbm.booleanOperation(t, band, UNI):
                raise RuntimeError('union ไม่สำเร็จ ' + bn)
            if t.lumps.count != 1:
                raise RuntimeError('%s ได้ %d ก้อน' % (bn, t.lumps.count))
            ap, mat = b.appearance, b.material
            bf = c.features.baseFeatures.add()
            bf.startEdit()
            try:
                c.bRepBodies.add(t, bf)
            finally:
                bf.finishEdit()
            nb = bf.bodies.item(bf.bodies.count - 1)
            c.features.removeFeatures.add(b)
            nb.name = bn
            for (attr, v) in (('material', mat), ('appearance', ap)):
                try:
                    setattr(nb, attr, v)
                except Exception:
                    pass
            print('%s: %.0f → %.0f mm3  %s' % (bn, v0, nb.volume * 1000, mm_bb(nb.boundingBox)))
            newbodies.append((bn, nb))
        hard = []
        for bn, nb in newbodies:
            ta = tbm.copy(nb)
            for o in root.allOccurrences:
                for j in range(o.bRepBodies.count):
                    ob = o.bRepBodies.item(j)
                    if not ob.isSolid or ob.name == bn or not ta.boundingBox.intersects(ob.boundingBox):
                        continue
                    a = tbm.copy(ta)
                    tbm.booleanOperation(a, tbm.copy(ob), INT)
                    v = a.volume * 1000
                    if v > 1.0:
                        hard.append('%s x %s/%s: %.1f mm3' % (bn, o.component.name, ob.name, v))
        print('ชน: %s' % (hard if hard else 'ไม่มี'))
        if hard:
            raise RuntimeError('ชน: ย้อนกลับ ไม่ save')
        design.attributes.add('autoDrommate', TAG, '1')
        app.activeDocument.save('autoDrommate: fenders closed at front/rear of wheel down to axle (159)')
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
    for nm, eye in (('left_front', (-120, -80, 90)), ('right_rear', (380, 300, 90))):
        try:
            vp = app.activeViewport
            cam = vp.camera
            cam.target = M(125 if nm == 'x' else (15 if nm == 'left_front' else 235), 110, 30)
            cam.eye = M(*eye)
            cam.upVector = adsk.core.Vector3D.create(0, 0, 1)
            cam.isSmoothTransition = False
            vp.camera = cam
            vp.refresh()
            vp.saveAsImageFile(RESULT_PREFIX + '_%s.png' % nm, 1600, 1000)
        except Exception:
            print('[ภาพไม่ได้] ' + traceback.format_exc().splitlines()[-1])
