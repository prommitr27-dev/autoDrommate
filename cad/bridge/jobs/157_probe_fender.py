# งาน 157 (2026-11-26): อ่านอย่างเดียว ไม่ save — รูปซุ้มล้อซ้าย/ขวา + ยาง + กระโปรง รอบล้อ (ทำฝาปิดล้อครึ่งบน, Joo "ยอมกว้าง")
app = adsk.core.Application.get()
design = adsk.fusion.Design.cast(app.activeProduct)
root = design.rootComponent
tbm = adsk.fusion.TemporaryBRepManager.get()
INT = adsk.fusion.BooleanTypes.IntersectionBooleanType
M = lambda x, y, z: adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)
want = ('Fender_L', 'Skirt_FL', 'Skirt_RL', 'Cover_Front', 'Cover_Rear', 'Wheel_Liner_L', 'Body1')
bodies = []
for o in root.allOccurrences:
    for j in range(o.bRepBodies.count):
        b = o.bRepBodies.item(j)
        if b.name in want and b.isSolid:
            if b.name == 'Body1' and '65mm' not in o.fullPathName:
                continue
            t = tbm.copy(b)
            tbm.transform(t, o.transform2)
            nm = b.name if b.name != 'Body1' else ('wheel ' + o.fullPathName.split('+')[-1][-12:])
            bodies.append((nm, t))
def seg(p0, p1, ax):
    out = []
    for nm, b in bodies:
        rod = tbm.createCylinderOrCone(M(*p0), 0.05, M(*p1), 0.05)
        if not rod.boundingBox.intersects(b.boundingBox):
            continue
        tbm.booleanOperation(rod, tbm.copy(b), INT)
        for i in range(rod.lumps.count):
            bb = rod.lumps.item(i).boundingBox
            if ax == 'x':
                out.append('%s x %.1f..%.1f' % (nm, bb.minPoint.x * 10, bb.maxPoint.x * 10))
            elif ax == 'y':
                out.append('%s y %.1f..%.1f' % (nm, -bb.maxPoint.y * 10, -bb.minPoint.y * 10))
            else:
                out.append('%s z %.1f..%.1f' % (nm, bb.minPoint.z * 10, bb.maxPoint.z * 10))
    return '; '.join(out)
for y in (70.0, 80.0, 110.0, 140.0, 150.0):
    for z in (24.0, 40.0, 56.0, 60.0, 66.0, 72.0, 76.0):
        print('x-ray y%.0f z%.0f: %s' % (y, z, seg((-10, y, z), (60, y, z), 'x')))
for x in (2.0, 4.0, 8.0, 15.0, 24.0):
    for y in (70.0, 75.0, 90.0, 110.0, 145.0, 150.0):
        print('z-ray x%.0f y%.0f: %s' % (x, y, seg((x, y, -30), (x, y, 100), 'z')))
for x in (2.0, 10.0, 24.0):
    for z in (24.0, 45.0, 57.0, 65.0):
        print('y-ray x%.0f z%.0f: %s' % (x, z, seg((x, 40, z), (x, 180, z), 'y')))
