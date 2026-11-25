# งาน 117 (2026-11-25): อ่านอย่างเดียว ตรวจผล job 116 — กรอบชิ้นหลัก + การซ่อน/แสดง + ภาพท้ายใกล้ ๆ (ไม่ save ไม่แก้แบบ)
import traceback
app = adsk.core.Application.get()
design = adsk.fusion.Design.cast(app.activeProduct)
root = design.rootComponent
KEYS = ('Battery_Door', 'LiPo_3S_5200', 'XT60', 'Skirt_', 'Standoffs', 'Deck_', 'Cover_', 'Floor_B', 'Front_Grille', 'Old PanTilt SERVO BASE', 'Fan_Cover')
for occ in root.occurrences:
    n = occ.component.name
    if not any(n.startswith(k) for k in KEYS):
        continue
    for i in range(occ.bRepBodies.count):
        b = occ.bRepBodies.item(i)
        bb = b.boundingBox
        print('B|%s|%s|occ_on %s|body_on %s|vol %.0f|x %.1f-%.1f y %.1f-%.1f z %.1f-%.1f' % (
            n, b.name, occ.isLightBulbOn, b.isLightBulbOn, b.volume * 1000,
            bb.minPoint.x * 10, bb.maxPoint.x * 10, -bb.maxPoint.y * 10, -bb.minPoint.y * 10, bb.minPoint.z * 10, bb.maxPoint.z * 10))
hidden = [o.component.name for o in root.occurrences if not o.isLightBulbOn]
print('HIDDEN occurrences:', hidden)
print('root bodies:', [(root.bRepBodies.item(i).name, root.bRepBodies.item(i).isLightBulbOn) for i in range(root.bRepBodies.count)])
# ภาพท้าย/หน้าใกล้ ๆ (ไม่เปลี่ยนการซ่อนในไฟล์)
vp = app.activeViewport
P = lambda x, y, z: adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)
for (tag, eye, tgt) in (('rear_close', (60, 520, 120), (130, 245, 30)), ('rear_low', (230, 420, 20), (130, 240, 30)),
                        ('front_close', (125, -260, 40), (125, 0, 30))):
    try:
        cam = vp.camera
        cam.isFitView = False
        cam.eye = P(*eye)
        cam.target = P(*tgt)
        cam.upVector = adsk.core.Vector3D.create(0, 0, 1)
        vp.camera = cam
        vp.refresh()
        adsk.doEvents()
        vp.saveAsImageFile(RESULT_PREFIX + '_' + tag + '.png', 1600, 1000)
        print('ภาพ', tag)
    except Exception:
        print('[image %s failed]\n' % tag + traceback.format_exc())
