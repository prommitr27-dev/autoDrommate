# งาน 138 (2026-11-26): อ่านอย่างเดียว — ซ่อนฝาหน้า/ฝาท้าย/Pan-Tilt ชั่วคราว ถ่ายภาพ PCA9685 บน Deck_Front แล้วเปิดคืน ไม่ save
design = adsk.fusion.Design.cast(app.activeProduct)
if design is None:
    raise RuntimeError('ไม่ใช่แบบหุ่น')
root = design.rootComponent
HIDE = ('Cover_Front', 'Cover_Rear', 'Old PanTilt', 'Cover parts', 'Face_Plate', 'Eye_', 'Front_Grille', 'Fan_Cover', 'Stripe_', 'Fender_')
hidden = []
for o in root.occurrences:
    if any(o.component.name.startswith(k) for k in HIDE) and o.isLightBulbOn:
        o.isLightBulbOn = False
        hidden.append(o)
print('ซ่อนชั่วคราว %d ชิ้น' % len(hidden))
def P(x, y, z): return adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)
vp = app.activeViewport
try:
    for tag, eye in (('iso', P(20, -60, 190)), ('top', P(125, 68, 330))):
        cam = vp.camera
        cam.target = P(125, 68, 62)
        cam.eye = eye
        cam.upVector = adsk.core.Vector3D.create(0, 0, 1) if tag == 'iso' else adsk.core.Vector3D.create(0, 1, 0)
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
