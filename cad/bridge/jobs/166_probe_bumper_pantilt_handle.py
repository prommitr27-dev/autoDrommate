# งาน 166 (2026-11-26): อ่านอย่างเดียว ไม่ save — เตรียมกันชนหน้า, ฝาครอบ Pan-Tilt, มือจับ, เส้นแบ่งแผง (Joo "โอเคหมดเลย ลองดู")
app = adsk.core.Application.get()
design = adsk.fusion.Design.cast(app.activeProduct)
root = design.rootComponent
tbm = adsk.fusion.TemporaryBRepManager.get()
INT = adsk.fusion.BooleanTypes.IntersectionBooleanType
M = lambda x, y, z: adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)
allb = []
for o in root.allOccurrences:
    for j in range(o.bRepBodies.count):
        b = o.bRepBodies.item(j)
        if b.isSolid:
            allb.append((o.component.name + '/' + b.name, b))
def seg(p0, p1, ax, filt=None):
    out = []
    rod0 = tbm.createCylinderOrCone(M(*p0), 0.05, M(*p1), 0.05)
    for nm, b in allb:
        if filt and not any(f in nm for f in filt):
            continue
        if not rod0.boundingBox.intersects(b.boundingBox):
            continue
        rod = tbm.copy(rod0)
        tbm.booleanOperation(rod, tbm.copy(b), INT)
        for i in range(rod.lumps.count):
            bb = rod.lumps.item(i).boundingBox
            k = {'x': (bb.minPoint.x * 10, bb.maxPoint.x * 10), 'y': (-bb.maxPoint.y * 10, -bb.minPoint.y * 10), 'z': (bb.minPoint.z * 10, bb.maxPoint.z * 10)}[ax]
            out.append('%s %.1f..%.1f' % (nm.split('/')[-1][:30], k[0], k[1]))
    return '; '.join(out) if out else 'โล่ง'
print('=== หน้า: แนว y (จากหน้าเข้าใน) ที่ x ต่าง ๆ')
for x in (45.0, 55.0, 100.0, 125.0, 150.0, 195.0, 205.0):
    for z in (8.0, 12.0, 16.0, 20.0, 25.0, 30.0, 40.0, 48.0):
        print('y x%.0f z%.0f: %s' % (x, z, seg((x, -15, z), (x, 40, z), 'y')))
print('=== หน้า: แนว z ที่ y -1 / 1 / 5')
for x in (55.0, 125.0, 195.0):
    for y in (-1.0, 1.0, 5.0):
        print('z x%.0f y%.0f: %s' % (x, y, seg((x, y, -15), (x, y, 60), 'z')))
print('=== Pan-Tilt ชิ้นทั้งหมด')
for nm, b in allb:
    if 'PanTilt' in nm or 'pan servo' in nm or 'mg996' in nm.lower() or 'Bracket' in nm or 'Brio' in nm or 'arm' in nm:
        bb = b.boundingBox
        print('PT %s x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (nm, bb.minPoint.x * 10, bb.maxPoint.x * 10, -bb.maxPoint.y * 10, -bb.minPoint.y * 10, bb.minPoint.z * 10, bb.maxPoint.z * 10))
print('=== Pan-Tilt หน้าตัด')
for z in (118.0, 130.0, 142.0, 148.0, 160.0, 175.0, 190.0, 197.0):
    print('x y79 z%.0f: %s' % (z, seg((50, 79, z), (200, 79, z), 'x')))
    print('y x125 z%.0f: %s' % (z, seg((125, 20, z), (125, 140, z), 'y')))
print('=== หลังคาฝาหลัง (มือจับ): แนว z ที่ x 125')
for y in (130.0, 150.0, 170.0, 190.0, 210.0, 225.0, 235.0):
    for x in (90.0, 125.0, 160.0):
        print('z x%.0f y%.0f: %s' % (x, y, seg((x, y, 60), (x, y, 160), 'z')))
print('=== ข้างฝา (เส้นแบ่งแผง): แนว x ที่ z 70/80/90/100')
for y in (30.0, 60.0, 100.0, 160.0, 200.0, 230.0):
    for z in (65.0, 80.0, 95.0, 105.0):
        print('x y%.0f z%.0f: %s' % (y, z, seg((-5, y, z), (60, y, z), 'x', ('Cover', 'Fender', 'Stripe'))))
