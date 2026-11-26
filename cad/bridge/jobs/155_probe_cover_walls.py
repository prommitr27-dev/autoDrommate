# งาน 155 (2026-11-26): อ่านอย่างเดียว ไม่ save — รูปผนังฝา (หาที่ใส่น็อต M3 แนวนอนยึดฝากับชั้นบน)
# แท่ง Ø1 แนว x ที่ z 58/62/90 ตามค่า y ต่าง ๆ และแนว y ที่ x ต่าง ๆ → ช่วงที่เป็นเนื้อฝา
app = adsk.core.Application.get()
design = adsk.fusion.Design.cast(app.activeProduct)
root = design.rootComponent
tbm = adsk.fusion.TemporaryBRepManager.get()
INT = adsk.fusion.BooleanTypes.IntersectionBooleanType
M = lambda x, y, z: adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)
cov = []
for o in root.allOccurrences:
    for j in range(o.bRepBodies.count):
        b = o.bRepBodies.item(j)
        if b.name in ('Cover_Front', 'Cover_Rear', 'Deck_Front', 'Deck_Rear'):
            cov.append(b)
def seg(p0, p1, ax):
    out = []
    for b in cov:
        rod = tbm.createCylinderOrCone(M(*p0), 0.05, M(*p1), 0.05)
        tbm.booleanOperation(rod, tbm.copy(b), INT)
        for i in range(rod.lumps.count):
            bb = rod.lumps.item(i).boundingBox
            if ax == 'x':
                out.append('%s x %.1f..%.1f' % (b.name[:7], bb.minPoint.x * 10, bb.maxPoint.x * 10))
            else:
                out.append('%s y %.1f..%.1f' % (b.name[:7], -bb.maxPoint.y * 10, -bb.minPoint.y * 10))
    return ', '.join(out)
for z in (56.0, 60.0, 64.0, 90.0):
    for y in (12.0, 17.0, 30.0, 165.0, 214.0, 230.0, 236.0, 240.0):
        print('แนว x z%.0f y%.0f: %s' % (z, y, seg((0, y, z), (250, y, z), 'x')))
for z in (56.0, 60.0):
    for x in (30.0, 34.0, 40.0, 60.0, 125.0, 210.0, 216.0, 220.0):
        print('แนว y z%.0f x%.0f: %s' % (z, x, seg((x, -5, z), (x, 255, z), 'y')))
