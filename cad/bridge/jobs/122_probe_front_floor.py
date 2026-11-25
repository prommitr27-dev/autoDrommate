# งาน 122 (2026-11-25): อ่านอย่างเดียว — แผนที่ว่าง/ทึบ บริเวณหน้าหุ่น เพื่อหาที่ติด IR TCRT5000 3 ตัว (ไม่ save)
# พิมพ์ตาราง x 20–230 (ทุก 2 mm) x y 0–40 (ทุก 2 mm) ที่ระดับ z: 2.5 (ในพื้น), 7, 12 (เหนือพื้น) และ -3 (ใต้พื้น)
# '#'=Floor_A/Floor_B, 'o'=body อื่น, '.'=ว่าง
app = adsk.core.Application.get()
design = adsk.fusion.Design.cast(app.activeProduct)
root = design.rootComponent
P = lambda x, y, z: adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)
IN = adsk.fusion.PointContainment.PointInsidePointContainment
bodies = []
for occ in root.allOccurrences:
    for i in range(occ.bRepBodies.count):
        b = occ.bRepBodies.item(i)
        if not b.isSolid:
            continue
        bb = b.boundingBox
        if -bb.maxPoint.y * 10 > 45 or bb.minPoint.z * 10 > 16:
            continue
        bodies.append(b)
print('bodies ใกล้หน้า:', len(bodies))
for b in bodies:
    bb = b.boundingBox
    print('  %s / %s | x %.1f-%.1f y %.1f-%.1f z %.1f-%.1f' % (b.assemblyContext.component.name if b.assemblyContext else '-', b.name,
          bb.minPoint.x * 10, bb.maxPoint.x * 10, -bb.maxPoint.y * 10, -bb.minPoint.y * 10, bb.minPoint.z * 10, bb.maxPoint.z * 10))
for z in (-3.0, 2.5, 7.0, 12.0):
    print('==== z %.1f   (แถว = y, คอลัมน์ x 20..230 ทุก 2)' % z)
    for y in range(0, 42, 2):
        row = []
        for x in range(20, 232, 2):
            ch = '.'
            for b in bodies:
                bb = b.boundingBox
                if not (bb.minPoint.x * 10 - 0.1 <= x <= bb.maxPoint.x * 10 + 0.1 and -bb.maxPoint.y * 10 - 0.1 <= y + 0.5 <= -bb.minPoint.y * 10 + 0.1
                        and bb.minPoint.z * 10 - 0.1 <= z <= bb.maxPoint.z * 10 + 0.1):
                    continue
                if b.pointContainment(P(x + 0.5, y + 0.5, z)) == IN:
                    ch = '#' if b.name.startswith('Floor_') else 'o'
                    if ch == '#':
                        break
            row.append(ch)
        print('y%3d %s' % (y, ''.join(row)))
