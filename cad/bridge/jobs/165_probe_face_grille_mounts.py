# งาน 165 (2026-11-26): อ่านอย่างเดียว ไม่ save — Joo: "ชิ้นนี้ยึดยังไง" (หน้ากาก Face_Plate + กระจังหน้า Front_Grille)
# ตรวจว่ารูยึดตามสคริปต์ AddStyleTrimV1 ยังตรงกันหลังยกชั้นบน +5 (job 116) และตัดมุม R15 (job 141)
app = adsk.core.Application.get()
design = adsk.fusion.Design.cast(app.activeProduct)
root = design.rootComponent
tbm = adsk.fusion.TemporaryBRepManager.get()
INT = adsk.fusion.BooleanTypes.IntersectionBooleanType
M = lambda x, y, z: adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)
bodies = []
for o in root.allOccurrences:
    for j in range(o.bRepBodies.count):
        b = o.bRepBodies.item(j)
        if b.isSolid and b.name in ('Face_Plate', 'Front_Grille', 'Cover_Front', 'Deck_Front', 'Skirt_FL', 'Skirt_FR', 'Floor_A'):
            bodies.append((b.name, b))
            bb = b.boundingBox
            print('BODY %s x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (b.name, bb.minPoint.x * 10, bb.maxPoint.x * 10, -bb.maxPoint.y * 10, -bb.minPoint.y * 10, bb.minPoint.z * 10, bb.maxPoint.z * 10))
        elif b.isSolid and ('grille' in b.name.lower() or 'face' in b.name.lower() or ('M3' in b.name and -b.boundingBox.minPoint.y * 10 < 25 and b.boundingBox.maxPoint.z * 10 < 115)):
            bb = b.boundingBox
            print('DUMMY %s / %s x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (o.component.name, b.name, bb.minPoint.x * 10, bb.maxPoint.x * 10, -bb.maxPoint.y * 10, -bb.minPoint.y * 10, bb.minPoint.z * 10, bb.maxPoint.z * 10))
def seg(p0, p1, ax):
    out = []
    for nm, b in bodies:
        rod = tbm.createCylinderOrCone(M(*p0), 0.05, M(*p1), 0.05)
        if not rod.boundingBox.intersects(b.boundingBox):
            continue
        tbm.booleanOperation(rod, tbm.copy(b), INT)
        for i in range(rod.lumps.count):
            bb = rod.lumps.item(i).boundingBox
            k = {'y': (-bb.maxPoint.y * 10, -bb.minPoint.y * 10), 'z': (bb.minPoint.z * 10, bb.maxPoint.z * 10)}[ax]
            out.append('%s %.1f..%.1f' % (nm, k[0], k[1]))
    return '; '.join(out) if out else 'โล่ง'
print('--- หน้ากาก: แนว y ผ่านรูยึด (เดิม z+0 และ z+5)')
for (x, z) in ((45.0, 100.0), (205.0, 100.0), (125.0, 56.0)):
    for dz in (0.0, 5.0):
        for dx in (0.0, 2.5):
            print('  (%.0f, z%.0f) dx%.1f: %s' % (x, z + dz, dx, seg((x + dx, -5, z + dz), (x + dx, 20, z + dz), 'y')))
print('--- กระจัง: แนว z ผ่านรูยึด (100,14) (150,14)')
for (x, y) in ((100.0, 14.0), (150.0, 14.0)):
    for dx in (0.0, 2.5):
        print('  (%.0f,%.0f) dx%.1f: %s' % (x, y, dx, seg((x + dx, y, 0), (x + dx, y, 70), 'z')))
