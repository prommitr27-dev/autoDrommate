# งาน 171 (2026-12-01): อ่านอย่างเดียว ไม่ save — ตรวจที่เว้นเสียบสายรอบบอร์ดชั้นบน (Joo: "ได้เว้นช่วงเสียบสายรึยัง มันจะชนขอบมั้ย")
# ดู engineering_project/25_CONNECTOR_CLEARANCE_2026-12-01.md
# 1) รายการ body ทั้งหมดในฝาเหนือชั้นบน (z > 54) ที่อยู่ในโซนบอร์ด  2) ยิงเส้นวัดพื้นแท่นกล้อง ก้อนมุม ซี่ในฝา  3) ภาพบน/เอียง ซ่อนฝาชั่วคราว
design = adsk.fusion.Design.cast(app.activeProduct)
if design is None:
    raise RuntimeError('ไม่ใช่แบบหุ่น')
root = design.rootComponent
tbm = adsk.fusion.TemporaryBRepManager.get()
INT = adsk.fusion.BooleanTypes.IntersectionBooleanType
M = lambda x, y, z: adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)

print('--- body เหนือชั้นบน (z max > 56, z min < 115, ในกรอบ x 20..230 y 0..250)')
bodies = []
for o in root.allOccurrences:
    if o.component.name.startswith('Wiring'):
        continue
    for j in range(o.bRepBodies.count):
        b = o.bRepBodies.item(j)
        if not b.isSolid:
            continue
        bb = b.boundingBox
        x0, x1 = bb.minPoint.x * 10, bb.maxPoint.x * 10
        y0, y1 = -bb.maxPoint.y * 10, -bb.minPoint.y * 10
        z0, z1 = bb.minPoint.z * 10, bb.maxPoint.z * 10
        if z1 > 56 and z0 < 115 and x1 > 20 and x0 < 230 and y1 > 0 and y0 < 250:
            bodies.append((o.component.name + '/' + b.name, b))
            if (x1 - x0) > 3 or (y1 - y0) > 3:
                print('%s / %s | x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (o.component.name, b.name, x0, x1, y0, y1, z0, z1))

def seg(p0, p1, ax):
    out = []
    for nm, b in bodies:
        rod = tbm.createCylinderOrCone(M(*p0), 0.05, M(*p1), 0.05)
        if not rod.boundingBox.intersects(b.boundingBox):
            continue
        tbm.booleanOperation(rod, tbm.copy(b), INT)
        for i in range(rod.lumps.count):
            bb = rod.lumps.item(i).boundingBox
            k = {'x': (bb.minPoint.x * 10, bb.maxPoint.x * 10), 'y': (-bb.maxPoint.y * 10, -bb.minPoint.y * 10), 'z': (bb.minPoint.z * 10, bb.maxPoint.z * 10)}[ax]
            out.append('%s %s %.1f..%.1f' % (nm.split('/')[-1][:30], ax, k[0], k[1]))
    return '; '.join(out)

print('--- A: เพดานเหนือ ESP32 / PCA9685 / แท่นกล้อง (z-ray จาก z 55 ถึง 120)')
for x in (115.0, 125.0, 135.0, 160.0, 165.0, 170.0, 175.0, 180.0, 190.0, 205.0):
    for y in (15.0, 25.0, 35.0, 40.0, 45.0, 60.0, 78.0):
        print('z-ray x%.0f y%.0f: %s' % (x, y, seg((x, y, 55), (x, y, 120), 'z')))
print('--- B: แท่นกล้องแนว x (หาขอบซ้ายขวา) และแนว y (หาขอบหลัง)')
for z in (76.0, 78.0, 79.0, 80.0, 81.0, 82.0, 84.0):
    print('x-ray y25 z%.0f: %s' % (z, seg((20, 25, z), (230, 25, z), 'x')))
    print('y-ray x170 z%.0f: %s' % (z, seg((170, 0, z), (170, 120, z), 'y')))
print('--- C: ด้านหน้า ESP32 (y-ray ที่ x ของบอร์ด) และด้านขวา')
for x in (165.0, 185.0, 205.0):
    for z in (64.0, 68.0, 72.0):
        print('y-ray x%.0f z%.0f: %s' % (x, z, seg((x, 0, z), (x, 110, z), 'y')))
for y in (20.0, 45.0, 70.0):
    for z in (64.0, 70.0):
        print('x-ray y%.0f z%.0f: %s' % (y, z, seg((150, y, z), (230, y, z), 'x')))
print('--- D: มุมหน้าซ้าย / XL4005 / น็อตยึดฝา')
for y in (14.0, 20.0, 27.0, 30.0, 33.0, 38.0, 45.0):
    for z in (58.0, 64.0):
        print('x-ray y%.0f z%.0f: %s' % (y, z, seg((20, y, z), (100, y, z), 'x')))
print('--- E: รอบ Pi 5 (ด้านหน้า y 120..150, ด้านหลัง y 206..245, ด้าน +x)')
for x in (35.0, 38.0, 41.0, 44.0, 47.0, 60.0, 80.0):
    for z in (62.0, 66.0):
        print('y-ray x%.0f z%.0f: %s' % (x, z, seg((x, 110, z), (x, 248, z), 'y')))
for y in (150.0, 155.0, 165.0, 175.0, 185.0, 195.0, 205.0):
    for z in (63.0, 70.0, 76.0):
        print('x-ray y%.0f z%.0f: %s' % (y, z, seg((20, y, z), (230, y, z), 'x')))

HIDE = ('Cover_Front', 'Cover_Rear', 'Old PanTilt', 'Cover parts', 'Face_Plate', 'Eye_', 'Front_Grille', 'Fan_Cover', 'Stripe_', 'Fender_',
        'Front_Bumper', 'PanTilt_Shroud', 'Top_Handle', 'Camera_Window_Cap', 'Cover_Post')
hidden = []
for o in root.occurrences:
    if any(o.component.name.startswith(k) for k in HIDE) and o.isLightBulbOn:
        o.isLightBulbOn = False
        hidden.append(o)
print('ซ่อนชั่วคราว %d ชิ้น' % len(hidden))
vp = app.activeViewport
try:
    for tag, tgt, eye, up in (('top', (125, 125, 60), (125, 125, 420), (0, 1, 0)),
                              ('iso_front', (125, 70, 62), (250, -90, 220), (0, 0, 1)),
                              ('iso_rear', (90, 190, 62), (-60, 330, 220), (0, 0, 1))):
        cam = vp.camera
        cam.target = M(*tgt)
        cam.eye = M(*eye)
        cam.upVector = adsk.core.Vector3D.create(*up)
        cam.isFitView = False
        vp.camera = cam
        vp.refresh()
        adsk.doEvents()
        vp.saveAsImageFile(RESULT_PREFIX + '_%s.png' % tag, 1600, 1000)
        print('ภาพ', tag)
finally:
    for o in hidden:
        o.isLightBulbOn = True
    print('เปิดคืนแล้ว, ไม่ได้ save')
