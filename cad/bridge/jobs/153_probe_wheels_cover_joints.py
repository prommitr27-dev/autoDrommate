# งาน 153 (2026-11-26): อ่านอย่างเดียว ไม่แก้ ไม่ save
# 1) ทุก body ที่อยู่นอกกรอบฐาน (x < 24 หรือ x > 226) หรือชื่อมีคำว่า wheel/tire/hub/Fender/Liner → bbox + ปริมาตร (หาขนาดล้อ ทำฝาครอบดุม)
# 2) body ที่ตัดผ่านจุดแม่เหล็กฝา 8 จุด เหนือ/ใต้ชั้นบน (z 40–60) → ดูว่าใต้ชั้นบนมีอะไรขวาง (เปลี่ยนแม่เหล็กเป็นน็อต M3)
app = adsk.core.Application.get()
design = adsk.fusion.Design.cast(app.activeProduct)
if design is None:
    raise RuntimeError('ยังไม่ได้เปิดแบบหุ่น')
root = design.rootComponent
tbm = adsk.fusion.TemporaryBRepManager.get()
INT = adsk.fusion.BooleanTypes.IntersectionBooleanType
M = lambda x, y, z: adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)
def bbs(bb):
    return 'x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (bb.minPoint.x * 10, bb.maxPoint.x * 10, -bb.maxPoint.y * 10, -bb.minPoint.y * 10, bb.minPoint.z * 10, bb.maxPoint.z * 10)
allb = []
for o in root.allOccurrences:
    for j in range(o.bRepBodies.count):
        b = o.bRepBodies.item(j)
        allb.append((o, b))
print('--- นอกกรอบฐาน / ล้อ')
for o, b in allb:
    bb = b.boundingBox
    x0, x1 = bb.minPoint.x * 10, bb.maxPoint.x * 10
    nm = (o.component.name + ' ' + b.name).lower()
    if x0 < 24 or x1 > 226 or any(k in nm for k in ('wheel', 'tire', 'tyre', 'hub', 'fender', 'liner', 'rim')):
        if x1 - x0 < 300:
            print('%s / %s | %s | vol %.0f | vis %d' % (o.fullPathName, b.name, bbs(bb), b.volume * 1000, int(o.isLightBulbOn and b.isLightBulbOn)))
print('--- ใต้/ที่จุดแม่เหล็ก (กระบอก Ø14 z 20–60)')
MAGS = [(31.0, 17.0), (219.0, 17.0), (70.0, 114.0), (175.0, 114.0), (31.0, 212.0), (219.0, 165.0), (219.0, 240.0), (31.0, 240.0)]
for (x, y) in MAGS:
    probe = tbm.createCylinderOrCone(M(x, y, 20.0), 0.7, M(x, y, 60.0), 0.7)
    out = []
    for o, b in allb:
        if not b.isSolid:
            continue
        if not b.boundingBox.intersects(probe.boundingBox):
            continue
        t = tbm.copy(b)
        a = tbm.copy(probe)
        tbm.booleanOperation(a, t, INT)
        if a.volume * 1000 > 0.5:
            bb = a.boundingBox
            out.append('%s [z %.1f..%.1f, %.0f mm3]' % (b.name, bb.minPoint.z * 10, bb.maxPoint.z * 10, a.volume * 1000))
    print('(%g,%g): %s' % (x, y, '; '.join(out)))
