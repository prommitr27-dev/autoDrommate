# งาน 127 (2026-11-25): dummy E-stop ใต้ฝาท้าย จาก 40x30 [สมมติ] เป็นฐานสี่เหลี่ยม 33x30 [จริง Joo 2026-11-25]
# ความลึกใต้แผงยังไม่รู้ → คงช่วง z เดิม (35 mm) [สมมติ]; ศูนย์กลาง (185, 210) เดิม; หัวปุ่ม/รู Ø22.4 ไม่แตะ
# ของเล็กลง → ไม่มีชิ้นใหม่ชน; ถ้า rebuild จากสคริปต์เดิม (ReshapeCoverV2) ต้องรันงานนี้ซ้ำ
import adsk.core, adsk.fusion
app = adsk.core.Application.get()
design = adsk.fusion.Design.cast(app.activeProduct)
root = design.rootComponent
tl = design.timeline
start = tl.markerPosition
OLD = 'E-stop body 40x30x35 [assumed]'
NEW = 'E-stop base 33x30 [Joo] depth 35 [assumed]'
EX, EY, W, D = 185.0, 210.0, 33.0, 30.0
M = lambda x, y, z: adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)
try:
    comp = old = None
    for occ in root.allOccurrences:
        b = occ.component.bRepBodies.itemByName(OLD)
        if b:
            comp, old = occ.component, b
    if old is None:
        print('ไม่พบ', OLD, '(อาจทำไปแล้ว) ข้าม')
    else:
        bb = old.boundingBox
        z0, z1 = bb.minPoint.z * 10, bb.maxPoint.z * 10
        tbm = adsk.fusion.TemporaryBRepManager.get()
        obb = adsk.core.OrientedBoundingBox3D.create(M(EX, EY, (z0 + z1) / 2), adsk.core.Vector3D.create(1, 0, 0),
                                                     adsk.core.Vector3D.create(0, 1, 0), W / 10.0, D / 10.0, (z1 - z0) / 10.0)
        bf = comp.features.baseFeatures.add()
        bf.startEdit()
        try:
            nb = comp.bRepBodies.add(tbm.createBox(obb), bf)
        finally:
            bf.finishEdit()
        nb = bf.bodies.item(0)
        nb.name = NEW
        try:
            nb.appearance = old.appearance
            nb.material = old.material
        except Exception as e:
            print('สี/วัสดุ:', e)
        comp.features.removeFeatures.add(old)
        print('แทนแล้ว: z %.1f–%.1f, x %.1f–%.1f, y %.1f–%.1f' % (z0, z1, EX - W / 2, EX + W / 2, EY - D / 2, EY + D / 2))
        app.activeDocument.save('autoDrommate: E-stop base 33x30 (127)')
        print('saved')
except Exception:
    tl.markerPosition = start
    tl.deleteAllAfterMarker()
    raise
