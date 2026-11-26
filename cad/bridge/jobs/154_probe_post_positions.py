# งาน 154 (2026-11-26): อ่านอย่างเดียว ไม่ save — เตรียมเปลี่ยนแม่เหล็กฝาเป็นน็อต M3 (Joo "ข้อหนึ่งโอเค")
# ที่ตำแหน่งเสาใหม่: (1) ผิวหลังคาฝา ล่าง/บน (แท่ง Ø3 ตัดกับ Cover_Front/Rear) (2) ชั้นบน (3) เสา Ø12 z 54–112.6 ชนอะไรบ้าง
app = adsk.core.Application.get()
design = adsk.fusion.Design.cast(app.activeProduct)
if design is None:
    raise RuntimeError('ยังไม่ได้เปิดแบบหุ่น')
root = design.rootComponent
tbm = adsk.fusion.TemporaryBRepManager.get()
INT = adsk.fusion.BooleanTypes.IntersectionBooleanType
M = lambda x, y, z: adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)
NEW = [(35.0, 17.0), (215.0, 17.0), (70.0, 114.0), (175.0, 114.0), (35.0, 214.0), (215.0, 165.0), (215.0, 236.0), (35.0, 236.0)]
OLD = [(31.0, 17.0), (219.0, 17.0), (70.0, 114.0), (175.0, 114.0), (31.0, 212.0), (219.0, 165.0), (219.0, 240.0), (31.0, 240.0)]
bodies = []
for o in root.allOccurrences:
    if o.component.name.startswith('Wiring'):
        continue
    for j in range(o.bRepBodies.count):
        b = o.bRepBodies.item(j)
        if b.isSolid:
            bodies.append((o.component.name, b))
def lumps(b, x, y, z0, z1, d):
    rod = tbm.createCylinderOrCone(M(x, y, z0), d / 20.0, M(x, y, z1), d / 20.0)
    t = tbm.copy(b)
    tbm.booleanOperation(rod, t, INT)
    out = []
    for i in range(rod.lumps.count):
        bb = rod.lumps.item(i).boundingBox
        out.append('z %.2f..%.2f' % (bb.minPoint.z * 10, bb.maxPoint.z * 10))
    return out
covers = [b for c, b in bodies if b.name in ('Cover_Front', 'Cover_Rear', 'Deck_Front', 'Deck_Rear')]
for (x, y), (ox, oy) in zip(NEW, OLD):
    print('=== ใหม่ (%g,%g)  เดิม (%g,%g)' % (x, y, ox, oy))
    for b in covers:
        l = lumps(b, x, y, 40.0, 130.0, 3.0)
        if l:
            print('   %s ที่ใหม่: %s' % (b.name, ', '.join(l)))
        l = lumps(b, ox, oy, 40.0, 130.0, 3.0)
        if l:
            print('   %s ที่เดิม: %s' % (b.name, ', '.join(l)))
    post = tbm.createCylinderOrCone(M(x, y, 54.0), 0.6, M(x, y, 112.6), 0.6)
    hits = []
    for c, b in bodies:
        if not b.boundingBox.intersects(post.boundingBox):
            continue
        a = tbm.copy(post)
        tbm.booleanOperation(a, tbm.copy(b), INT)
        v = a.volume * 1000
        if v > 0.5:
            bb = a.boundingBox
            hits.append('%s/%s %.0f mm3 z %.1f..%.1f' % (c, b.name, v, bb.minPoint.z * 10, bb.maxPoint.z * 10))
    print('   เสา Ø12 ชน: %s' % ('; '.join(hits) if hits else 'ไม่มี'))
