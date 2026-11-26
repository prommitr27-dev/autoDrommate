# งาน 162 (2026-11-26): ฝาปิดช่องกล้องหน้า (Joo: "ไม่ได้มีกล้องแล้ว ทำช่องปิดไว้ก่อน แบบยังเป็นรูที่ใส่กล้องได้")
# ช่องเดิม (งาน 161): หน้ากาก Face_Plate เปิด x 78–172 z 83–106 (y 2–7.6); ผนังฝาหน้าเปิด x 80–170 z 85–106 (y 7.6–10)
#   แท่น Brio หลังผนัง: พื้น z 79–82 y 10–41.5 x 74–176, ผนังข้าง x 71.6–74 / 176–178.4
# ชิ้นใหม่ Camera_Window_Cap (พิมพ์, สีเดียวกับหน้ากาก): ไม่แก้ช่องในฝา/หน้ากาก → เอาฝาออกใส่กล้องได้เหมือนเดิม
#   ปลั๊ก x 80.2–169.8 z 85.2–105.8 y 2.0–10.0 (หน้าเรียบกับหน้ากาก) + ปีกหลังผนัง x 74.4–175.6 z 82.0–108.0 y 10.0–12.4
#   + ขาวางบนพื้นแท่น x 85–165 y 12.4–26 z 82.0–84.4; ใส่จากด้านในตอนเปิดฝา
#   ยึด M3x10 หัวจม 2 ตัวแนวดิ่งที่ (95,20) (155,20) ทะลุขา + พื้นแท่น (3) + น็อต M3 ใต้พื้นแท่น
#   พิมพ์หน้าปลั๊กลงเตียง ไม่ต้อง support
# ลบชิ้นจำลอง Brio หน้า (ไม่ได้ติดตั้ง) เพราะตอนนี้ฝาอยู่ที่นั้น; ตรวจชน > 1 mm3 = ย้อนกลับ ไม่ save
import traceback
TAG = 'front_camera_window_cap_v1'
BOLTS = [(95.0, 20.0), (155.0, 20.0)]
ZF = 82.0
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
def zc(x, y, z0, z1, d0, d1=None):
    return tbm.createCylinderOrCone(M(x, y, z0), d0 / 20.0, M(x, y, z1), (d1 if d1 is not None else d0) / 20.0)
def mm_bb(bb):
    return 'x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (bb.minPoint.x * 10, bb.maxPoint.x * 10, -bb.maxPoint.y * 10, -bb.minPoint.y * 10, bb.minPoint.z * 10, bb.maxPoint.z * 10)
if design.attributes.itemByName('autoDrommate', TAG):
    print('ทำไปแล้ว (ข้าม)')
else:
    start = tl.markerPosition
    try:
        fp = cf = None
        for o in root.allOccurrences:
            b = o.component.bRepBodies.itemByName('Face_Plate')
            if b:
                fp = b
            b = o.component.bRepBodies.itemByName('Cover_Front')
            if b:
                cfo, cfc, cf = o, o.component, b
        if fp is None or cf is None:
            raise RuntimeError('ไม่พบ Face_Plate / Cover_Front')
        cap = box(80.2, 2.0, 85.2, 169.8, 10.0, 105.8)
        tbm.booleanOperation(cap, box(74.4, 10.0, ZF, 175.6, 12.4, 108.0), UNI)
        tbm.booleanOperation(cap, box(85.0, 12.3, ZF, 165.0, 26.0, ZF + 2.4), UNI)
        dums = []
        t = tbm.copy(cf)
        for (x, y) in BOLTS:
            tbm.booleanOperation(cap, zc(x, y, ZF - 1, ZF + 3.4, 3.2), DIF)
            tbm.booleanOperation(cap, zc(x, y, ZF + 2.41, ZF + 0.8, 6.4, 3.0), DIF)
            tbm.booleanOperation(t, zc(x, y, ZF - 4.0, ZF + 0.5, 3.2), DIF)
            dums.append(('M3x10 countersunk bolt [ISO 10642] window cap @(%.0f,%.0f)' % (x, y), zc(x, y, ZF + 0.8, ZF - 7.6, 3.0)))
            dums.append(('M3 hex nut [ISO 4032, round approx] under camera shelf @(%.0f,%.0f)' % (x, y), zc(x, y, ZF - 3.05, ZF - 5.45, 5.5)))
        print('Cover_Front ช่วงพื้นแท่นที่ (95,20): ตรวจหนา', end=' ')
        rod = zc(95.0, 20.0, 60.0, 100.0, 0.5)
        tbm.booleanOperation(rod, tbm.copy(cf), INT)
        print(', '.join('z %.1f..%.1f' % (rod.lumps.item(i).boundingBox.minPoint.z * 10, rod.lumps.item(i).boundingBox.maxPoint.z * 10) for i in range(rod.lumps.count)))
        ap, mat = cf.appearance, cf.material
        bf = cfc.features.baseFeatures.add()
        bf.startEdit()
        try:
            cfc.bRepBodies.add(t, bf)
        finally:
            bf.finishEdit()
        nb = bf.bodies.item(bf.bodies.count - 1)
        cfc.features.removeFeatures.add(cf)
        nb.name = 'Cover_Front'
        try:
            nb.appearance, nb.material = ap, mat
        except Exception:
            pass
        # ลบ Brio หน้า (ชิ้นจำลอง ไม่ได้ติดตั้ง)
        for o in root.allOccurrences:
            if o.component.name.startswith('Cover parts (dummy)'):
                c = o.component
                for i in range(c.bRepBodies.count - 1, -1, -1):
                    b = c.bRepBodies.item(i)
                    if b.name.startswith('Brio front camera'):
                        c.features.removeFeatures.add(b)
                        print('ลบ dummy: ' + b.name)
        occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        occ.component.name = 'Camera_Window_Cap v1'
        bf = occ.component.features.baseFeatures.add()
        bf.startEdit()
        try:
            occ.component.bRepBodies.add(cap, bf).name = 'Camera_Window_Cap'
        finally:
            bf.finishEdit()
        cb = bf.bodies.item(0)
        try:
            cb.appearance, cb.material = fp.appearance, fp.material
        except Exception:
            pass
        print('Camera_Window_Cap %s  %.0f mm3' % (mm_bb(cb.boundingBox), cb.volume * 1000))
        docc = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        docc.component.name = 'Window cap fasteners (dummy)'
        bf = docc.component.features.baseFeatures.add()
        bf.startEdit()
        try:
            for nm, tt in dums:
                docc.component.bRepBodies.add(tt, bf).name = nm
        finally:
            bf.finishEdit()
        sap = design.appearances.itemByName('AD stand-in (not a made part)')
        for i in range(bf.bodies.count):
            if sap:
                bf.bodies.item(i).appearance = sap
        for o in (occ, docc):
            try:
                o.isGrounded = True
            except Exception:
                pass
        checks = [('Camera_Window_Cap', tbm.copy(cb))] + dums
        dn = set(n for n, _ in checks)
        hard = []
        for nm, ta in checks:
            for o in root.allOccurrences:
                for j in range(o.bRepBodies.count):
                    ob = o.bRepBodies.item(j)
                    if not ob.isSolid or ob.name in dn or not ta.boundingBox.intersects(ob.boundingBox):
                        continue
                    a = tbm.copy(ta)
                    tbm.booleanOperation(a, tbm.copy(ob), INT)
                    v = a.volume * 1000
                    if v > 1.0:
                        hard.append('%s x %s/%s: %.1f mm3' % (nm, o.component.name, ob.name, v))
        print('ชน: %s' % (hard if hard else 'ไม่มี'))
        if hard:
            raise RuntimeError('ชน: ย้อนกลับ ไม่ save')
        design.attributes.add('autoDrommate', TAG, '1')
        app.activeDocument.save('autoDrommate: front camera window cap, 2x M3 into camera shelf (162)')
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
        cam.target = M(125, 10, 90)
        cam.eye = M(60, -250, 160)
        cam.upVector = adsk.core.Vector3D.create(0, 0, 1)
        cam.isSmoothTransition = False
        vp.camera = cam
        vp.refresh()
        vp.saveAsImageFile(RESULT_PREFIX + '_front.png', 1600, 1000)
    except Exception:
        print('[ภาพไม่ได้] ' + traceback.format_exc().splitlines()[-1])
