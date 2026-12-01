# งาน 183 (2026-12-01): อ่านอย่างเดียว ไม่ save — ตรวจที่ว่างผังชั้นบน v5b (หลังงาน 181 เจอเสาฝา (100,77) และ (150,77))
# v5b: PCA9685 อยู่ที่เดิม (ไม่ย้าย), XL4015 #1 หน้าซ้าย x 47–108, XL4015 #2 ย้ายไปชั้นหลัง x 130–191 y 125–162, MINI560 Pi ไปหน้าซ้าย x 42–75 y 56–74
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
ZONES = [('Z1 XL4015 #1 front-left x44.5-110.5 y12-49 (board 47-108 + terminals)', box(44.5, 12.0, 54.2, 110.5, 49.0, 79.0)),
         ('Z2 MINI560 Pi front-left x40-77 y54-76', box(40.0, 54.0, 54.2, 77.0, 76.0, 62.0)),
         ('Z3 XL4015 #2 rear x127.5-193.5 y125-162', box(127.5, 125.0, 54.2, 193.5, 162.0, 79.0)),
         ('Z4 wide rear x115-220 y115-180', box(115.0, 115.0, 54.2, 220.0, 180.0, 80.0)),
         ('Z5 Pi +x side plugs x115-150 y150-206', box(115.0, 150.0, 54.2, 150.0, 206.0, 80.0))]
for zn, z in ZONES:
    print('---', zn)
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
print('--- Deck_Rear top z at a few points (z-ray 40..80)')
def zhit(x, y):
    out = []
    for o in root.allOccurrences:
        if o.component.name.startswith(SKIP):
            continue
        for j in range(o.bRepBodies.count):
            b = o.bRepBodies.item(j)
            if not b.isSolid:
                continue
            rod = tbm.createCylinderOrCone(M(x, y, 40), 0.05, M(x, y, 110), 0.05)
            if not rod.boundingBox.intersects(b.boundingBox):
                continue
            tbm.booleanOperation(rod, tbm.copy(b), INT)
            for i in range(rod.lumps.count):
                bb = rod.lumps.item(i).boundingBox
                out.append('%s z %.1f..%.1f' % (b.name[:26], bb.minPoint.z * 10, bb.maxPoint.z * 10))
    return '; '.join(out)
for x in (130.0, 145.0, 160.0, 175.0, 190.0):
    for y in (125.0, 135.0, 145.0, 155.0, 162.0):
        print('z-ray x%.0f y%.0f: %s' % (x, y, zhit(x, y)))
