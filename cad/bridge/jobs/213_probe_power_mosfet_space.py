# งาน 213 อ่านอย่างเดียว: หาที่ว่างบนชั้นบนสำหรับ power board 50x30 และโมดูล MOSFET 34x17 (ไม่ save)
app = adsk.core.Application.get()
design = adsk.fusion.Design.cast(app.activeProduct)
root = design.rootComponent
tbm = adsk.fusion.TemporaryBRepManager.get()
INT = adsk.fusion.BooleanTypes.IntersectionBooleanType
M = lambda x, y, z: adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)
V = adsk.core.Vector3D.create
def box(x0, y0, z0, x1, y1, z1):
    return tbm.createBox(adsk.core.OrientedBoundingBox3D.create(M((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), V(1, 0, 0), V(0, 1, 0), (x1 - x0) / 10.0, (y1 - y0) / 10.0, (z1 - z0) / 10.0))
print('version', app.activeDocument.dataFile.versionNumber)
R = (120, 220, 83, 242)
L = []
for o in root.allOccurrences:
    for j in range(o.bRepBodies.count):
        b = o.bRepBodies.item(j)
        k = b.boundingBox
        a = (k.minPoint.x * 10, k.maxPoint.x * 10, -k.maxPoint.y * 10, -k.minPoint.y * 10, k.minPoint.z * 10, k.maxPoint.z * 10)
        if b.isSolid and a[1] > R[0] and a[0] < R[1] and a[3] > R[2] and a[2] < R[3] and a[5] > 47 and a[4] < 80:
            L.append((o.component.name, b, a, tbm.copy(b)))
            print('B %-32s %-50s x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (o.component.name[:32], b.name[:50], *a))
def hit(t, a, decks):
    tot = 0.0
    for c, b, k, tb in L:
        if (b.name in ('Deck_Front', 'Deck_Rear')) != decks and decks:
            continue
        if not (a[0] < k[1] and a[1] > k[0] and a[2] < k[3] and a[3] > k[2] and a[4] < k[5] and a[5] > k[4]):
            continue
        u = tbm.copy(t)
        tbm.booleanOperation(u, tb, INT)
        tot += u.volume * 1000
    return tot
def scan(label, w, d, zt, mx, my, xs, ys):
    good = []
    for y in ys:
        for x in xs:
            a = (x, x + w, y, y + d, 50.0, 54.0)
            t = box(a[0], a[2], a[4], a[1], a[3], a[5])
            if t.volume * 1000 - hit(t, a, True) > 1.0:
                continue
            a = (x - mx, x + w + mx, y - my, y + d + my, 54.05, zt)
            if hit(box(a[0], a[2], a[4], a[1], a[3], a[5]), a, False) > 1.0:
                continue
            good.append((x, y))
    print(label, 'ตำแหน่งที่ได้', len(good))
    rows = {}
    for x, y in good:
        rows.setdefault(y, []).append(x)
    for y in sorted(rows):
        print('   y', y, 'x', rows[y])
# พื้นเต็มทั้งแผ่น, เว้นสาย: power board ด้านยาว 8 mm, MOSFET ปลาย 8 mm
scan('power board 50x30 (ยาวตาม x) z ถึง 73', 50, 30, 73.0, 1, 8, range(120, 172, 3), range(124, 214, 3))
scan('power board 30x50 (ยาวตาม y) z ถึง 73', 30, 50, 73.0, 8, 1, range(120, 192, 3), range(124, 194, 3))
scan('MOSFET 34x17 (ยาวตาม x) z ถึง 72', 34, 17, 72.0, 8, 1, range(120, 188, 3), range(83, 225, 3))
scan('MOSFET 17x34 (ยาวตาม y) z ถึง 72', 17, 34, 72.0, 1, 8, range(120, 205, 3), range(83, 208, 3))
