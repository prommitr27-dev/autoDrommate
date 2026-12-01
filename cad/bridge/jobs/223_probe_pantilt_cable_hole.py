# งาน 223 อ่านอย่างเดียว: รูสายบนฐาน Pan-Tilt เดิมกับฝาครอบ (shroud) (ไม่ save)
app = adsk.core.Application.get()
root = adsk.fusion.Design.cast(app.activeProduct).rootComponent
K = {}
for o in root.allOccurrences:
    for j in range(o.bRepBodies.count):
        b = o.bRepBodies.item(j)
        for k, c in (('Old PanTilt SERVO BASE', 'B'), ('Old PanTilt BASE COVER A', 'a'), ('Old PanTilt BASE COVER B', 'b'), ('Cover_Front', 'C'), ('PanTilt_Shroud', 'S'), ('Old PanTilt SERVO FRAME', 'F')):
            if o.component.name.startswith(k):
                K.setdefault(c, []).append(b)
        if o.component.name.startswith('mg996R'):
            K.setdefault('m', []).append(b)
for b in K['S'] + K['B']:
    k = b.boundingBox
    print(b.name, k.minPoint.x * 10, k.maxPoint.x * 10, -k.maxPoint.y * 10, -k.minPoint.y * 10, k.minPoint.z * 10, k.maxPoint.z * 10)
def at(x, y, z):
    p = adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)
    for c, bs in K.items():
        for b in bs:
            if b.boundingBox.contains(p) and b.pointContainment(p) == adsk.fusion.PointContainment.PointInsidePointContainment:
                return c
    return '.'
for z in (118.5, 130.5, 142.5, 146.5, 160.5):
    print('z', z, 'x 66.5..184 ทุก 2 / y 36.5.. ทุก 4')
    for y in range(36, 124, 4):
        print('%3d %s' % (y, ''.join(at(x + 0.5, y + 0.5, z) for x in range(66, 185, 2))))
print('ละเอียด z 142.5 และ 148.5: x 80..100 ทุก 1, y 66..94 ทุก 1')
for y in range(66, 95):
    print('%3d %s   %s' % (y, ''.join(at(x + 0.3, y + 0.3, 142.5) for x in range(78, 101)), ''.join(at(x + 0.3, y + 0.3, 148.5) for x in range(78, 101))))
print('ผนัง shroud แนว x ที่ y 80:')
for z in range(146, 195, 4):
    print(z, ''.join(at(x + 0.3, 80.3, z + 0.3) for x in range(86, 166)))
