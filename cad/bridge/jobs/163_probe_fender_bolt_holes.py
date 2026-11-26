# งาน 163 (2026-11-26): อ่านอย่างเดียว ไม่ save — Joo: "รูน็อตของซุ้มล้อไม่ตรง" → ตรวจแนวรู M3 ของงาน 160 ทีละจุด
# แท่งแนว x ที่ศูนย์รูและรอบ ๆ (±1.0 / ±2.5) → เนื้อแต่ละชิ้น; และหน้าตัดแท่นซุ้ม (แนว z/y) รอบจุดยึด
app = adsk.core.Application.get()
design = adsk.fusion.Design.cast(app.activeProduct)
root = design.rootComponent
tbm = adsk.fusion.TemporaryBRepManager.get()
INT = adsk.fusion.BooleanTypes.IntersectionBooleanType
M = lambda x, y, z: adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)
want = ('Fender_L', 'Fender_R', 'Cover_Front', 'Cover_Rear')
bodies = []
for o in root.allOccurrences:
    for j in range(o.bRepBodies.count):
        b = o.bRepBodies.item(j)
        if b.isSolid and (b.name in want or 'fender' in b.name.lower()):
            bodies.append((b.name[:40], b))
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
            out.append('%s %.1f..%.1f' % (nm, k[0], k[1]))
    return '; '.join(out)
for (x0, x1) in ((5.0, 40.0), (210.0, 245.0)):
    for y in (100.0, 122.0):
        for dy, dz in ((0, 0), (0, 2.5), (0, -2.5), (2.5, 0), (-2.5, 0), (0, 4.0), (0, -4.0)):
            print('x-ray y%.1f z%.1f: %s' % (y + dy, 74 + dz, seg((x0, y + dy, 74 + dz), (x1, y + dy, 74 + dz), 'x')))
for x in (20.0, 25.0, 225.0, 230.0):
    for y in (100.0, 122.0):
        print('z-ray x%.0f y%.0f: %s' % (x, y, seg((x, y, 50.0), (x, y, 90.0), 'z')))
    for z in (72.0, 74.0, 76.0):
        print('y-ray x%.0f z%.0f: %s' % (x, z, seg((x, 80.0, z), (x, 140.0, z), 'y')))
# ชิ้นที่ชื่อมี fender ทั้งหมด
for nm, b in bodies:
    bb = b.boundingBox
    print('BODY %s x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (nm, bb.minPoint.x * 10, bb.maxPoint.x * 10, -bb.maxPoint.y * 10, -bb.minPoint.y * 10, bb.minPoint.z * 10, bb.maxPoint.z * 10))
