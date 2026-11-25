# งาน 128 (2026-11-25): ไฟสถานะ LED 5 mm สองสี แดง/เขียว (Joo เลือก) บนหลังคาฝาท้าย ข้าง E-stop หันขึ้น
# รู Ø5.1 (LED Ø5 [สเปกทั่วไป LED 5 mm] + 0.1) ทะลุหลังคา; ขอบ LED Ø5.8 หนา 1 อยู่ใต้หลังคา กันหลุดออกด้านบน + กาวร้อนจากใน
# ตำแหน่ง (160, 210): ซ้ายของ E-stop (ฐาน x 168.5–201.5) 8.5 mm; ไม่ทับ KCD4/ฟิวส์/Pi (ตรวจชนท้ายงาน)
# ความสูงหลังคาอ่านจากชิ้นจำลอง E-stop (หัววางบนหลังคา, ฐานแปะใต้หลังคา) ไม่เดาค่า
import adsk.core, adsk.fusion
app = adsk.core.Application.get()
design = adsk.fusion.Design.cast(app.activeProduct)
root = design.rootComponent
tl = design.timeline
start = tl.markerPosition
TAG = 'status_led_v1'
X, Y, HOLE = 160.0, 210.0, 5.1
M = lambda x, y, z: adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)
tbm = adsk.fusion.TemporaryBRepManager.get()
FO = adsk.fusion.FeatureOperations


def cyl(z0, z1, d):
    return tbm.createCylinderOrCone(M(X, Y, z0), d / 20.0, M(X, Y, z1), d / 20.0)


def find(name):
    for occ in root.allOccurrences:
        b = occ.component.bRepBodies.itemByName(name)
        if b:
            return occ.component, b
    raise RuntimeError('ไม่พบ ' + name)


try:
    if design.attributes.itemByName('autoDrommate', TAG):
        print('ทำไปแล้ว ข้าม')
    else:
        _, head = find('E-stop head 28x10 [assumed]')
        dc, base = find('E-stop base 33x30 [Joo] depth 35 [assumed]')
        z_top = head.boundingBox.minPoint.z * 10
        z_bot = base.boundingBox.maxPoint.z * 10
        print('หลังคา z %.2f–%.2f (หนา %.2f)' % (z_bot, z_top, z_top - z_bot))
        cc, cover = find('Cover_Rear')
        PC = adsk.fusion.PointContainment
        mid = M(X, Y, (z_top + z_bot) / 2)
        if cover.pointContainment(mid) != PC.PointInsidePointContainment:
            raise RuntimeError('จุด (160,210) ที่ความสูงหลังคาไม่อยู่ในเนื้อ Cover_Rear — หลังคาไม่เรียบตรงนี้ ยกเลิก')
        for dz in (-1.0, 1.0):  # ต้องเป็นอากาศใต้/เหนือหลังคา
            p = M(X, Y, (z_bot - dz) if dz > 0 else (z_top - dz))
            if cover.pointContainment(p) == PC.PointInsidePointContainment:
                raise RuntimeError('หลังคาหนาไม่ตรงตามที่อ่านได้ ยกเลิก')
        # เจาะรู
        bf = cc.features.baseFeatures.add()
        bf.startEdit()
        try:
            cc.bRepBodies.add(cyl(z_bot - 1, z_top + 1, HOLE), bf)
        finally:
            bf.finishEdit()
        col = adsk.core.ObjectCollection.create()
        col.add(bf.bodies.item(0))
        v0 = cover.volume
        ci = cc.features.combineFeatures.createInput(cc.bRepBodies.itemByName('Cover_Rear'), col)
        ci.operation = FO.CutFeatureOperation
        ci.isKeepToolBodies = False
        cc.features.combineFeatures.add(ci)
        print('Cover_Rear %+.1f mm3' % ((cc.bRepBodies.itemByName('Cover_Rear').volume - v0) * 1000))
        # ชิ้นจำลอง LED: ขอบ Ø5.8 x1 ใต้หลังคา, ตัว Ø5 ยาว 7.6 เหนือขอบ, ขา 2 x 0.5 ยาว 15 ลงล่าง (รวม 3 ขา ห่อเป็นกล่อง)
        bf2 = dc.features.baseFeatures.add()
        bf2.startEdit()
        try:
            parts = [('Status LED 5mm bicolor red/green (flange 5.8)', cyl(z_bot - 1.0, z_bot, 5.8)),
                     ('Status LED 5mm bicolor red/green (body + dome)', cyl(z_bot, z_bot + 7.6, 5.0))]
            obb = adsk.core.OrientedBoundingBox3D.create(M(X, Y, z_bot - 1.0 - 7.5), adsk.core.Vector3D.create(1, 0, 0),
                                                         adsk.core.Vector3D.create(0, 1, 0), 0.6, 0.15, 1.5)
            parts.append(('Status LED leads x3 (bend + 3-pin plug)', tbm.createBox(obb)))
            for nm, s in parts:
                dc.bRepBodies.add(s, bf2)
        finally:
            bf2.finishEdit()
        for i, (nm, _) in enumerate(parts):
            b = bf2.bodies.item(i)
            b.name = nm
            try:
                b.appearance = base.appearance
            except Exception:
                pass
        print('LED โผล่เหนือหลังคา %.1f mm' % (z_bot + 7.6 - z_top))
        # ตรวจชนชิ้น LED กับทุก body
        bodies = adsk.core.ObjectCollection.create()
        for occ in root.allOccurrences:
            for i in range(occ.bRepBodies.count):
                bodies.add(occ.bRepBodies.item(i))
        ii = design.createInterferenceInput(bodies)
        ii.areCoincidentFacesIncluded = False
        res = design.analyzeInterference(ii)
        bad = 0
        for i in range(res.count):
            r = res.item(i)
            n1, n2 = r.entityOne.name, r.entityTwo.name
            if 'Status LED' in n1 or 'Status LED' in n2:
                print('ชน: %s x %s %.1f mm3' % (n1, n2, r.interferenceBody.volume * 1000))
                bad += 1
        print('LED ชน %d คู่' % bad)
        if bad:
            raise RuntimeError('LED ชนชิ้นอื่น ยกเลิกทั้งงาน')
        design.attributes.add('autoDrommate', TAG, '1')
        app.activeDocument.save('autoDrommate: status LED on rear cover (128)')
        print('saved')
except Exception:
    tl.markerPosition = start
    tl.deleteAllAfterMarker()
    raise
