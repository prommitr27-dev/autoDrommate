# งาน 170 (2026-11-26): ย้ายช่องลมออกด้านหน้าไปด้านข้าง (Joo: "ช่องลมด้านหน้าถูกเฟรมหน้าปิดทับ ย้ายไปด้านข้างได้ไหม")
# เดิม (ReshapeCoverV2 + ยก +5): ผนังหน้า Cover_Front ช่อง 5 ช่อง 3 x 40 ที่ x 40/46/52/58/64 z 63–103 ถูกหน้ากาก Face_Plate บัง
# ใหม่: อุดช่องเดิม; เจาะผนังข้างฝาหน้า ซ้าย (x 26–28.4) และขวา (x 221.6–224) ข้างละ 5 ช่อง 3 x 18 ที่ y 46/52/58/64/70 z 66–84
#   พื้นที่รวม 2 x 5 x 3 x 18 = 540 mm² (เดิม 600 แต่ถูกบัง) ; หลบ: ก้อนรับน็อตฝา y 30–42 z 54–64, เส้นแบ่งแผง y 25 / z 88, ซุ้มล้อ y ≥ 63 อยู่นอก x 26
import traceback
TAG = 'move_front_vents_to_sides_v1'
OLD_X = (40.0, 46.0, 52.0, 58.0, 64.0)
NEW_Y = (46.0, 52.0, 58.0, 64.0, 70.0)
Z0, Z1 = 66.0, 84.0
design = adsk.fusion.Design.cast(app.activeProduct)
root = design.rootComponent
tl = design.timeline
tbm = adsk.fusion.TemporaryBRepManager.get()
UNI = adsk.fusion.BooleanTypes.UnionBooleanType
DIF = adsk.fusion.BooleanTypes.DifferenceBooleanType
INT = adsk.fusion.BooleanTypes.IntersectionBooleanType
M = lambda x, y, z: adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)
V = adsk.core.Vector3D.create
def box(x0, y0, z0, x1, y1, z1):
    return tbm.createBox(adsk.core.OrientedBoundingBox3D.create(M((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), V(1, 0, 0), V(0, 1, 0),
                                                                abs(x1 - x0) / 10.0, abs(y1 - y0) / 10.0, abs(z1 - z0) / 10.0))
def seg_y(b, x, z):
    rod = tbm.createCylinderOrCone(M(x, 0, z), 0.01, M(x, 20, z), 0.01)
    tbm.booleanOperation(rod, tbm.copy(b), INT)
    return ['%.1f..%.1f' % (-rod.lumps.item(i).boundingBox.maxPoint.y * 10, -rod.lumps.item(i).boundingBox.minPoint.y * 10) for i in range(rod.lumps.count)]
if design.attributes.itemByName('autoDrommate', TAG):
    print('ทำไปแล้ว (ข้าม)')
else:
    start = tl.markerPosition
    try:
        fc = cf = None
        for o in root.allOccurrences:
            b = o.component.bRepBodies.itemByName('Cover_Front')
            if b:
                fc, cf = o.component, b
        print('ก่อน: แนว y ที่ x 41.5 z 80: %s' % seg_y(cf, 41.5, 80.0))
        t = tbm.copy(cf)
        for x in OLD_X:
            tbm.booleanOperation(t, box(x - 0.05, 7.6, 62.9, x + 3.05, 10.0, 103.1), UNI)
        for y in NEW_Y:
            tbm.booleanOperation(t, box(25.0, y, Z0, 29.4, y + 3.0, Z1), DIF)
            tbm.booleanOperation(t, box(220.6, y, Z0, 225.0, y + 3.0, Z1), DIF)
        if t.lumps.count != 1:
            raise RuntimeError('ได้ %d ก้อน' % t.lumps.count)
        nm, ap, mat, v0 = cf.name, cf.appearance, cf.material, cf.volume * 1000
        bf = fc.features.baseFeatures.add()
        bf.startEdit()
        try:
            fc.bRepBodies.add(t, bf)
        finally:
            bf.finishEdit()
        nb = bf.bodies.item(bf.bodies.count - 1)
        fc.features.removeFeatures.add(cf)
        nb.name = nm
        try:
            nb.appearance, nb.material = ap, mat
        except Exception:
            pass
        print('Cover_Front: %.0f → %.0f mm3' % (v0, nb.volume * 1000))
        print('หลัง: แนว y ที่ x 41.5 z 80: %s (ต้องเห็นผนัง 7.6..10)' % seg_y(nb, 41.5, 80.0))
        # ช่องข้างต้องโล่งทะลุ และไม่มีอะไรบังด้านนอก
        rod = tbm.createCylinderOrCone(M(-5, 59.5, 75.0), 0.05, M(40, 59.5, 75.0), 0.05)
        hits = []
        for o in root.allOccurrences:
            for j in range(o.bRepBodies.count):
                ob = o.bRepBodies.item(j)
                if not ob.isSolid or not rod.boundingBox.intersects(ob.boundingBox):
                    continue
                a = tbm.copy(rod)
                tbm.booleanOperation(a, tbm.copy(ob), INT)
                if a.lumps.count:
                    hits.append(ob.name)
        print('แนวผ่านช่องซ้าย y 59.5 z 75 (x −5..40): %s' % (hits if hits else 'โล่ง'))
        design.attributes.add('autoDrommate', TAG, '1')
        app.activeDocument.save('autoDrommate: front vents moved to cover side walls (170)')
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
        cam.target = M(27, 60, 75)
        cam.eye = M(-130, -40, 130)
        cam.upVector = V(0, 0, 1)
        cam.isSmoothTransition = False
        vp.camera = cam
        vp.refresh()
        vp.saveAsImageFile(RESULT_PREFIX + '_left.png', 1600, 1000)
    except Exception:
        print('[ภาพไม่ได้] ' + traceback.format_exc().splitlines()[-1])
