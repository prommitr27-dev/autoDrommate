# งาน 158 (2026-11-26): ซุ้มล้อ (Fender_L/R) ต่อแผ่นปิดข้างล้อครึ่งบน (Joo: เลือก "ฝาปิดซุ้มล้อ" "ปิดแค่ครึ่งล้อ", "ยอมกว้าง")
# ล้อ Ø68 [สเปก ชื่อโมเดล "实际外径68mm"] ศูนย์ (y 110, z 24); ยางด้านนอก x 1.2 / 248.8 [Fusion bbox]
# ซุ้มเดิม (งาน 157): โค้งรัศมีใน ~42.3–43.5 นอก ~46.4–46.9 ศูนย์ (110,24) ด้านนอกสุด x 3 / 247; ยึดผนังฝาด้วย heat-set เดิม → ถอดได้ทั้งชิ้นเหมือนเดิม
# เพิ่ม: แผ่นข้างหนา 1.6 ห่างยาง 0.8 (x −1.2..0.4 / 249.6..251.2) รูปครึ่งวงกลม R47 เหนือแนวเพลา (z ≥ 24) + แถบเชื่อม R43.6–47 จากแผ่นถึงซุ้ม (x ถึง 4 / 246)
#   → หุ่นกว้าง 252.4 mm (เดิม 247.6) Joo ยอม; พิมพ์ตะแคงเอาแผ่นข้างลงเตียง ไม่ต้อง support
# ตรวจชน > 1 mm3 = ย้อนกลับ ไม่ save
import traceback
TAG = 'fender_side_half_cover_v1'
YC, ZC, RO, RB = 110.0, 24.0, 47.0, 43.6
SIDES = [('Fender_L', -1.2, 0.4, 4.0), ('Fender_R', 249.6, 251.2, 246.0)]   # (body, แผ่น x0, x1, แถบถึง x)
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
if design.attributes.itemByName('autoDrommate', TAG):
    print('ทำไปแล้ว (ข้าม)')
else:
    start = tl.markerPosition
    try:
        newbodies = []
        for (bn, x0, x1, xb) in SIDES:
            occ = c = b = None
            for o in root.allOccurrences:
                bb_ = o.component.bRepBodies.itemByName(bn)
                if bb_:
                    occ, c, b = o, o.component, bb_
            if b is None:
                raise RuntimeError('ไม่พบ ' + bn)
            if not occ.transform2.isEqualTo(adsk.core.Matrix3D.create()):
                raise RuntimeError(bn + ' transform ไม่ใช่ identity')
            t = tbm.copy(b)
            upper = box(min(x0, xb) - 1, YC - RO - 1, ZC, max(x1, xb) + 1, YC + RO + 1, ZC + RO + 1)
            plate = tbm.copy(xcyl(x0, x1, RO))
            tbm.booleanOperation(plate, tbm.copy(upper), INT)
            band = xcyl(min(x0, xb), max(x0, xb) if xb > x0 else max(x1, xb), RO)
            band = xcyl(min(x0, x1, xb), max(x0, x1, xb), RO)
            tbm.booleanOperation(band, xcyl(min(x0, x1, xb) - 1, max(x0, x1, xb) + 1, RB), DIF)
            tbm.booleanOperation(band, tbm.copy(upper), INT)
            v0 = b.volume * 1000
            if not tbm.booleanOperation(t, plate, UNI) or not tbm.booleanOperation(t, band, UNI):
                raise RuntimeError('union ไม่สำเร็จ ' + bn)
            if t.lumps.count != 1:
                raise RuntimeError('%s ได้ %d ก้อน (แผ่นไม่ติดซุ้ม)' % (bn, t.lumps.count))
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
                    if not ob.isSolid or ob.name == bn:
                        continue
                    if not ta.boundingBox.intersects(ob.boundingBox):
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
        app.activeDocument.save('autoDrommate: fenders with upper-half side covers 1.6 thick, width 252.4 (158)')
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
    try:
        vp = app.activeViewport
        cam = vp.camera
        cam.target = M(60, 110, 30)
        cam.eye = M(-200, 20, 120)
        cam.upVector = adsk.core.Vector3D.create(0, 0, 1)
        cam.isSmoothTransition = False
        vp.camera = cam
        vp.refresh()
        vp.saveAsImageFile(RESULT_PREFIX + '_left.png', 1600, 1000)
    except Exception:
        print('[ภาพไม่ได้] ' + traceback.format_exc().splitlines()[-1])
