# งาน 203 (2026-12-01): อ่านอย่างเดียว ไม่ save — เตรียมหมุนบอร์ดขยาย ESP32 180° (พอร์ตหันหลัง) ตามขนาดจริง 64 x 50
# 1) รูปแบบรู/เสาเดิมใต้ standoff ESP32 4 ต้น (160,26) (209,27) (166,78) (193,78): ช่องว่างใน Deck_Front รอบแต่ละจุด z 49–55
# 2) ราง Mini360 เดิม (x 160–181 y 82–97) มีเนื้อเท่าไร
# 3) จุดรูใหม่ที่คาด: แถวหน้า y 19.8 x 174.4 / 201.4, แถวหลัง y 68.3 x 161.5 / 207.5 → deck ตรงนั้นทึบไหม, มีอะไรเหนือ deck z 54–64 ในรัศมี 4
# 4) โซนใหม่: บอร์ด x 159.5–209.5 y 18–82 z 54–80 และโซนปลั๊ก x 176–193 y 82–100 z 54–75 มีชิ้นไหนอยู่บ้าง
design = adsk.fusion.Design.cast(app.activeProduct)
root = design.rootComponent
tbm = adsk.fusion.TemporaryBRepManager.get()
INT = adsk.fusion.BooleanTypes.IntersectionBooleanType
DIF = adsk.fusion.BooleanTypes.DifferenceBooleanType
M = lambda x, y, z: adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)
V = adsk.core.Vector3D.create
def box(x0, y0, z0, x1, y1, z1):
    return tbm.createBox(adsk.core.OrientedBoundingBox3D.create(M((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), V(1, 0, 0), V(0, 1, 0),
                                                                abs(x1 - x0) / 10.0, abs(y1 - y0) / 10.0, abs(z1 - z0) / 10.0))
def cyl(x, y, z0, z1, d): return tbm.createCylinderOrCone(M(x, y, z0), d / 20.0, M(x, y, z1), d / 20.0)
def rng(bb):
    return 'x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (bb.minPoint.x * 10, bb.maxPoint.x * 10, -bb.maxPoint.y * 10, -bb.minPoint.y * 10, bb.minPoint.z * 10, bb.maxPoint.z * 10)
def body(name):
    for o in root.allOccurrences:
        b = o.component.bRepBodies.itemByName(name)
        if b:
            return b
deck = body('Deck_Front')
print('version', app.activeDocument.dataFile.versionNumber, 'timeline', design.timeline.markerPosition, '/', design.timeline.count)
print('Deck_Front', rng(deck.boundingBox), '%.1f mm3' % (deck.volume * 1000))
def void(t):
    v = tbm.copy(t); tbm.booleanOperation(v, tbm.copy(deck), DIF)
    out = ['%.1f mm3' % (v.volume * 1000)]
    for i in range(v.lumps.count):
        out.append('[%s]' % rng(v.lumps.item(i).boundingBox))
    return ' '.join(out)
def solid(t):
    v = tbm.copy(t); tbm.booleanOperation(v, tbm.copy(deck), INT)
    return v.volume * 1000
print('--- 1) ช่องว่างใต้ standoff เดิม (กล่อง 10x10 z 48–56)')
for (x, y) in [(160, 26), (209, 27), (166, 78), (193, 78)]:
    print('  (%d,%d): void %s' % (x, y, void(box(x - 5, y - 5, 48, x + 5, y + 5, 56))))
print('--- 2) เนื้อราง Mini360 เหนือ deck z 54–58: %.1f mm3' % solid(box(158, 80.5, 54.05, 183, 99, 58)))
print('--- 3) รูใหม่ที่คาด')
for (x, y) in [(174.4, 19.8), (201.4, 19.8), (161.5, 68.3), (207.5, 68.3)]:
    c = cyl(x, y, 50, 54, 7.0)
    print('  (%.1f,%.1f): deck ทึบ %.1f / %.1f mm3' % (x, y, solid(c), c.volume * 1000))
def who(t, label):
    print('--- 4) %s %s' % (label, rng(t.boundingBox)))
    for o in root.allOccurrences:
        for j in range(o.bRepBodies.count):
            b = o.bRepBodies.item(j)
            if not b.isSolid or not t.boundingBox.intersects(b.boundingBox):
                continue
            v = tbm.copy(t); tbm.booleanOperation(v, tbm.copy(b), INT)
            if v.volume * 1000 > 0.5:
                print('   %s / %s: %.1f mm3 %s' % (o.component.name[:40], b.name[:60], v.volume * 1000, rng(v.boundingBox)))
who(box(159.5, 11, 54.05, 209.5, 82, 80), 'โซนบอร์ดใหม่ (รวมเสาอากาศยื่น ~7)')
who(box(176, 82, 54.05, 193, 100, 75), 'โซนปลั๊ก USB-C งอฉาก')
who(box(160, 98, 54.05, 182, 114, 62), 'โซน Mini360 ใหม่ที่คิดไว้')
