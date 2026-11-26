# งาน 160 (2026-11-26): ซุ้มล้อยึดฝาด้วยรูทะลุ + M3 + น็อตตัวเมีย แทน heat-set (Joo: "วิธียึดเจาะทะลุเลยใช้น็อต M3 ยึด")
# เดิม: heat-set ในแท่นยึดของซุ้ม (x 22–26 / 224–228) ที่ y 100 / 120 z 72, น็อตขันจากในฝา
# ใหม่: อุดรู heat-set เดิม; รู Ø3.2 ทะลุแท่นยึดซุ้ม (x 18–26 / 224–232) + ผนังฝา (x 26–28.4 / 221.6–224) ที่ z 74
#   ที่ y 100 และ y 122 (เลื่อนจาก 120 ให้รูอยู่ในฝาหลังทั้งรู ไม่คร่อมรอยต่อฝาที่ y 120)
#   M3x14 หัวกลม [ISO 7380/7045] หัวอยู่ด้านนอกบนแท่น (เหนือผิวโค้งซุ้ม z ≤ 70.9) + น็อต M3 ด้านในฝา [แท่น 8 + ผนัง 2.4 + น็อต 2.4 = 12.8]
# ตรวจชน > 1 mm3 = ย้อนกลับ ไม่ save
import traceback
TAG = 'fender_through_bolts_v1'
ZB = 74.0
OLD = [100.0, 120.0]
NEW = [100.0, 122.0]
# (fender, cover face out, ผนังใน, ทิศเข้าใน, แท่นนอก x, heat-set x0..x1)
SIDES = [('Fender_L', 26.0, 28.4, +1.0, 18.0, (22.0, 26.0), 'L'), ('Fender_R', 224.0, 221.6, -1.0, 232.0, (224.0, 228.0), 'R')]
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
def xc(x0, x1, y, z, d):
    return tbm.createCylinderOrCone(M(x0, y, z), d / 20.0, M(x1, y, z), d / 20.0)
def find(name):
    for o in root.allOccurrences:
        b = o.component.bRepBodies.itemByName(name)
        if b:
            if not o.transform2.isEqualTo(adsk.core.Matrix3D.create()):
                raise RuntimeError(name + ' transform ไม่ใช่ identity')
            return o, o.component, b
    raise RuntimeError('ไม่พบ ' + name)
def replace(c, old, tmp):
    nm, ap, mat = old.name, old.appearance, old.material
    bf = c.features.baseFeatures.add()
    bf.startEdit()
    try:
        c.bRepBodies.add(tmp, bf)
    finally:
        bf.finishEdit()
    nb = bf.bodies.item(bf.bodies.count - 1)
    c.features.removeFeatures.add(old)
    nb.name = nm
    for (attr, v) in (('material', mat), ('appearance', ap)):
        try:
            setattr(nb, attr, v)
        except Exception:
            pass
    return nb
if design.attributes.itemByName('autoDrommate', TAG):
    print('ทำไปแล้ว (ข้าม)')
else:
    start = tl.markerPosition
    try:
        edits, dums = {}, []
        def tmp_of(bn):
            if bn not in edits:
                o, c, b = find(bn)
                edits[bn] = (c, b, tbm.copy(b))
            return edits[bn][2]
        for (fn, cout, cin, sg, pout, hs, tag) in SIDES:
            t = tmp_of(fn)
            o_, c_, fb = find(fn)
            for y in OLD:                      # อุดรู heat-set เดิม (เฉพาะในเนื้อแท่น)
                plug = xc(hs[0] - 0.1, hs[1], y, 72.0, 4.8)
                pad = xc(min(pout, cout), max(pout, cout), y, 72.0, 4.8)
                tbm.booleanOperation(plug, pad, INT)
                tbm.booleanOperation(t, plug, UNI)
            for y in NEW:
                tbm.booleanOperation(t, xc(pout - sg * 1.0, cout + sg * 0.5, y, ZB, 3.2), DIF)
                cn = 'Cover_Front' if y < 120 else 'Cover_Rear'
                tc = tmp_of(cn)
                tbm.booleanOperation(tc, xc(cout - sg * 0.5, cin + sg * 0.5, y, ZB, 3.2), DIF)
                dums.append(('M3x14 button head bolt head D5.7x1.65 [ISO 7380] fender %s y%.0f' % (tag, y), xc(pout - sg * 1.65, pout, y, ZB, 5.7)))
                dums.append(('M3x14 bolt shank D3 fender %s y%.0f' % (tag, y), xc(pout, pout + sg * 14.0, y, ZB, 3.0)))
                dums.append(('M3 hex nut [ISO 4032, round approx] inside cover fender %s y%.0f' % (tag, y), xc(cin + sg * 0.05, cin + sg * 2.45, y, ZB, 5.5)))
        for bn, (c, b, t) in edits.items():
            v0 = b.volume * 1000
            if t.lumps.count != 1:
                raise RuntimeError('%s ได้ %d ก้อน' % (bn, t.lumps.count))
            nb = replace(c, b, t)
            print('%s: %.0f → %.0f mm3' % (bn, v0, nb.volume * 1000))
        n = 0
        for o in root.allOccurrences:
            if o.component.name.startswith('Trim parts (dummy)'):
                c = o.component
                for i in range(c.bRepBodies.count - 1, -1, -1):
                    b = c.bRepBodies.item(i)
                    if b.name.startswith('heat-set fender'):
                        c.features.removeFeatures.add(b)
                        n += 1
        print('ลบ dummy heat-set ซุ้ม %d' % n)
        docc = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        docc.component.name = 'Fender M3 fasteners (dummy)'
        bf = docc.component.features.baseFeatures.add()
        bf.startEdit()
        try:
            for nm, tt in dums:
                docc.component.bRepBodies.add(tt, bf).name = nm
        finally:
            bf.finishEdit()
        sap = design.appearances.itemByName('AD stand-in (not a made part)')
        if sap:
            for i in range(bf.bodies.count):
                bf.bodies.item(i).appearance = sap
        try:
            docc.isGrounded = True
        except Exception:
            pass
        dn = set(nm for nm, _ in dums)
        hard = []
        for nm, ta in dums:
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
        app.activeDocument.save('autoDrommate: fenders through-bolted M3x14 + nut instead of heat-set (160)')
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
