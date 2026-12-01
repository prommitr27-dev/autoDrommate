# งาน 181 (2026-12-01): อ่านอย่างเดียว ไม่ save — หาว่าอะไรชน XL4015 ในงาน 178 (รอบ 2 ชน 5 จุด)
# 1) เนื้อชิ้นไหนอยู่ในโซน XL4015 #1/#2 (กล่องรวมขั้วสาย z 59–77) พิมพ์กรอบของแต่ละก้อนที่ตัดกัน
# 2) ยิงเส้นวัดขอบ Cover_Front รอบโซน #2 (ซุ้มล้อ/ผนังซ้าย?)
# 3) รายการ PCA9685 ทุก occurrence (รวมที่ซ้อน) + กรอบ body เพื่อดูว่าทำไมจุดชน 5 เห็น PCA ที่ตำแหน่งเดิม
design = adsk.fusion.Design.cast(app.activeProduct)
if design is None:
    raise RuntimeError('ไม่ใช่แบบหุ่น')
root = design.rootComponent
tbm = adsk.fusion.TemporaryBRepManager.get()
INT = adsk.fusion.BooleanTypes.IntersectionBooleanType
M = lambda x, y, z: adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)
V = adsk.core.Vector3D.create
def box(x0, y0, z0, x1, y1, z1):
    return tbm.createBox(adsk.core.OrientedBoundingBox3D.create(M((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), V(1, 0, 0), V(0, 1, 0),
                                                                abs(x1 - x0) / 10.0, abs(y1 - y0) / 10.0, abs(z1 - z0) / 10.0))
def rng(bb):
    return 'x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (bb.minPoint.x * 10, bb.maxPoint.x * 10, -bb.maxPoint.y * 10, -bb.minPoint.y * 10, bb.minPoint.z * 10, bb.maxPoint.z * 10)

print('design type', design.designType, 'timeline', design.timeline.markerPosition, '/', design.timeline.count)
SKIP = ('Wiring', 'Upper deck boards v4')
ZONES = [('XL4015 #1 zone', box(47.5, 13.0, 59.0, 113.5, 50.0, 77.0)),
         ('XL4015 #2 zone', box(47.5, 56.0, 59.0, 113.5, 93.0, 77.0))]
for zn, z in ZONES:
    print('---', zn, rng(z.boundingBox))
    for o in root.allOccurrences:
        if o.component.name.startswith(SKIP):
            continue
        for j in range(o.bRepBodies.count):
            b = o.bRepBodies.item(j)
            if not b.isSolid or not z.boundingBox.intersects(b.boundingBox):
                continue
            t = tbm.copy(z)
            tbm.booleanOperation(t, tbm.copy(b), INT)
            v = t.volume * 1000
            if v > 0.5:
                print('  %s / %s: %.1f mm3' % (o.fullPathName, b.name, v))
                for i in range(t.lumps.count):
                    print('      lump', rng(t.lumps.item(i).boundingBox))

def seg(p0, p1, ax, only=None):
    out = []
    for o in root.allOccurrences:
        if o.component.name.startswith(SKIP):
            continue
        for j in range(o.bRepBodies.count):
            b = o.bRepBodies.item(j)
            if not b.isSolid or (only and not b.name.startswith(only)):
                continue
            rod = tbm.createCylinderOrCone(M(*p0), 0.05, M(*p1), 0.05)
            if not rod.boundingBox.intersects(b.boundingBox):
                continue
            tbm.booleanOperation(rod, tbm.copy(b), INT)
            for i in range(rod.lumps.count):
                bb = rod.lumps.item(i).boundingBox
                k = {'x': (bb.minPoint.x * 10, bb.maxPoint.x * 10), 'y': (-bb.maxPoint.y * 10, -bb.minPoint.y * 10), 'z': (bb.minPoint.z * 10, bb.maxPoint.z * 10)}[ax]
                out.append('%s %s %.1f..%.1f' % (b.name[:28], ax, k[0], k[1]))
    return '; '.join(out)
print('--- x-ray รอบโซน #2 (จากผนังซ้ายเข้าไป)')
for y in (56.0, 60.0, 65.0, 70.0, 75.0, 80.0, 85.0, 90.0, 93.0, 98.0):
    for z in (62.0, 70.0, 76.0):
        print('x-ray y%.0f z%.0f: %s' % (y, z, seg((20, y, z), (125, y, z), 'x')))
print('--- y-ray ที่ x ของบอร์ด')
for x in (48.0, 52.0, 60.0, 80.0, 100.0, 112.0):
    for z in (62.0, 70.0, 76.0):
        print('y-ray x%.0f z%.0f: %s' % (x, z, seg((x, 5, z), (x, 125, z), 'y')))
print('--- z-ray เหนือ #1 (น็อตฝาปิดช่องกล้อง/พื้นแท่น)')
for x in (55.0, 70.0, 85.0, 90.0, 95.0, 100.0, 106.0):
    for y in (15.0, 20.0, 30.0, 45.0):
        print('z-ray x%.0f y%.0f: %s' % (x, y, seg((x, y, 55), (x, y, 100), 'z')))

print('--- PCA9685 ทุก occurrence')
for o in root.allOccurrences:
    if 'PCA9685' in o.fullPathName:
        t = o.transform2.translation
        print('%s | ground %s | tr %.2f %.2f %.2f mm' % (o.fullPathName, o.isGrounded, t.x * 10, -t.y * 10, t.z * 10))
        for j in range(o.bRepBodies.count):
            b = o.bRepBodies.item(j)
            if b.name in ('Body33', 'Body1') or 'board' in b.name.lower():
                print('    %s %s' % (b.name, rng(b.boundingBox)))
