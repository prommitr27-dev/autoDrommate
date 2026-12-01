# งาน 226 อ่านอย่างเดียว: ตรวจชน + ที่เสียบสายซ้ำบน v106
import traceback
app = adsk.core.Application.get()
design = adsk.fusion.Design.cast(app.activeProduct)
root = design.rootComponent
ok_all = True
if ok_all:
    # ตรวจชน
    try:
        bodies = adsk.core.ObjectCollection.create()
        names = {}
        for occ in root.allOccurrences:
            for i in range(occ.bRepBodies.count):
                b = occ.bRepBodies.item(i)
                if b.isSolid:
                    bodies.add(b)
        for i in range(root.bRepBodies.count):
            b = root.bRepBodies.item(i)
            if b.isSolid:
                bodies.add(b)
        print('ตรวจชน %d bodies' % bodies.count)
        ii = design.createInterferenceInput(bodies)
        try:
            ii.areCoincidentFacesIncluded = False
        except Exception:
            pass
        res = design.analyzeInterference(ii)

        def nm(e):
            try:
                oc = e.assemblyContext
                return (oc.component.name if oc else e.parentComponent.name) + ' / ' + e.name
            except Exception:
                return str(e)
        rows = []
        for j in range(res.count):
            r = res.item(j)
            try:
                v = r.interferenceBody.volume * 1000.0
            except Exception:
                v = -1
            rows.append((v, nm(r.entityOne), nm(r.entityTwo)))
        rows.sort(reverse=True)
        print('ชนทั้งหมด %d คู่' % len(rows))
        for (v, a, b) in rows:
            print('  %.1f mm3 | %s  x  %s' % (v, a, b))
    except Exception:
        print('[interference failed]\n' + traceback.format_exc())


# ---- พื้นที่หัวปลั๊ก/สาย (keep-out) ----
tbm = adsk.fusion.TemporaryBRepManager.get()
INT = adsk.fusion.BooleanTypes.IntersectionBooleanType
M = lambda x, y, z: adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)
V = adsk.core.Vector3D.create
KEEP = [('ESP32 USB-C plug L-shape 17x12x10', 176, 84.0, 69.0, 193, 96.0, 79.0),
        ('Pi USB-C plug straight 12.35x25x8 front', 38.02, 125, 58.5, 50.38, 150, 67.0),
        ('Pi USB-A pair 35 long (y190-204)', 121.1, 190, 61.8, 156.1, 204, 79.0),
        ('Pi LAN side body', 118, 152, 61.6, 121.1, 168, 75.0),
        ('XL4015 IN wires', 37.6, 25, 60.6, 45.0, 35, 70.6),
        ('XL4015 OUT wires 8', 112.0, 32, 60.6, 118.5, 42, 70.6),
        ('MINI560 servo IN wires 10', 136.2, 147, 54.5, 146.2, 161, 62.0),
        ('MINI560 servo OUT wires up', 179.2, 147, 57.1, 183.5, 161, 70.0),
        ('MINI560 Pi OUT wires y60-71', 37.2, 60, 54.5, 42.2, 71, 62.0),
        ('MINI560 Pi IN wires 10', 75.2, 60, 54.5, 85.2, 74, 62.0),
        ('Mini360 IN wires y85-90.8', 150.5, 85.5, 54.5, 158.5, 90.8, 60.0),
        ('Mini360 OUT wires 8', 175.5, 85.5, 54.5, 183.5, 94, 60.0),
        ('PCA9685 rear 6-pin Dupont h14', 121, 94.0, 63.0, 143, 100, 80.0),
        ('Power board terminal wires front 9+8', 157.5, 166, 60.6, 202.5, 183, 70.0),
        ('MOSFET wires front 8', 186, 118, 57, 200, 126.2, 66),
        ('MOSFET wires rear 6', 186, 160.2, 57, 200, 166.2, 66),
        ('ESP32 top Dupont rows L', 160, 20, 77.1, 166, 78, 86), ('ESP32 top Dupont rows R', 203, 20, 77.1, 209, 78, 86)]
print('version', app.activeDocument.dataFile.versionNumber)
for nm_, x0, y0, z0, x1, y1, z1 in KEEP:
    t = tbm.createBox(adsk.core.OrientedBoundingBox3D.create(M((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), V(1, 0, 0), V(0, 1, 0), (x1 - x0) / 10.0, (y1 - y0) / 10.0, (z1 - z0) / 10.0))
    out = []
    for o in root.allOccurrences:
        for j in range(o.bRepBodies.count):
            ob = o.bRepBodies.item(j)
            if not ob.isSolid or not t.boundingBox.intersects(ob.boundingBox):
                continue
            u = tbm.copy(t)
            try:
                tbm.booleanOperation(u, tbm.copy(ob), INT)
            except Exception:
                continue
            if u.volume * 1000 > 1.0:
                k = u.boundingBox
                out.append('%s %.0f mm3 x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (ob.name[:45], u.volume * 1000, k.minPoint.x * 10, k.maxPoint.x * 10, -k.maxPoint.y * 10, -k.minPoint.y * 10, k.minPoint.z * 10, k.maxPoint.z * 10))
    print('KEEP %-42s %s' % (nm_, out if out else 'ว่าง'))
