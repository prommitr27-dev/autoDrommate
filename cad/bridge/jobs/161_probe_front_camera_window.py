# งาน 161 (2026-11-26): อ่านอย่างเดียว ไม่ save — ช่องกล้อง Brio ด้านหน้า (Joo: ไม่มีกล้องหน้าแล้ว ทำฝาปิดช่องไว้ก่อน แต่ยังใส่กล้องได้)
app = adsk.core.Application.get()
design = adsk.fusion.Design.cast(app.activeProduct)
root = design.rootComponent
tbm = adsk.fusion.TemporaryBRepManager.get()
INT = adsk.fusion.BooleanTypes.IntersectionBooleanType
M = lambda x, y, z: adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)
print('--- body ที่อยู่หน้าฝา (y < 45, z > 60)')
bodies = []
for o in root.allOccurrences:
    for j in range(o.bRepBodies.count):
        b = o.bRepBodies.item(j)
        bb = b.boundingBox
        if not b.isSolid:
            continue
        if -bb.minPoint.y * 10 > -5 and -bb.maxPoint.y * 10 < 45 and bb.maxPoint.z * 10 > 60:
            print('%s / %s | x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (o.component.name, b.name, bb.minPoint.x * 10, bb.maxPoint.x * 10, -bb.maxPoint.y * 10, -bb.minPoint.y * 10, bb.minPoint.z * 10, bb.maxPoint.z * 10))
            bodies.append((o.component.name + '/' + b.name, b))
def seg(p0, p1, ax):
    out = []
    for nm, b in bodies:
        rod = tbm.createCylinderOrCone(M(*p0), 0.05, M(*p1), 0.05)
        if not rod.boundingBox.intersects(b.boundingBox):
            continue
        tbm.booleanOperation(rod, tbm.copy(b), INT)
        for i in range(rod.lumps.count):
            bb = rod.lumps.item(i).boundingBox
            k = {'x': (bb.minPoint.x * 10, bb.maxPoint.x * 10), 'y': (-bb.maxPoint.y * 10, -bb.minPoint.y * 10), 'z': (bb.minPoint.z * 10, bb.maxPoint.z * 10)}[ax]
            out.append('%s %s %.1f..%.1f' % (nm.split('/')[-1][:28], ax, k[0], k[1]))
    return '; '.join(out)
for x in (70.0, 78.0, 85.0, 125.0, 165.0, 172.0, 180.0):
    for z in (78.0, 82.0, 90.0, 100.0, 104.0, 108.0):
        print('y-ray x%.0f z%.0f: %s' % (x, z, seg((x, -10, z), (x, 50, z), 'y')))
for z in (85.0, 95.0):
    for y in (-2.0, 0.5, 3.0, 6.0, 8.5, 10.5, 13.0):
        print('x-ray y%.1f z%.0f: %s' % (y, z, seg((0, y, z), (250, y, z), 'x')))
for x in (60.0, 90.0, 125.0):
    for y in (-2.0, 0.5, 3.0, 6.0, 8.5, 10.5, 13.0):
        print('z-ray x%.0f y%.1f: %s' % (x, y, seg((x, y, 55), (x, y, 120), 'z')))
