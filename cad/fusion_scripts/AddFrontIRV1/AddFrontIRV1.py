# autoDrommate — IR TCRT5000 (ตัวเปล่า) 2 ตัวที่มุมหน้า ฝังในพื้น A (2026-11-25)
# TCRT5000 ตัวเปล่า 10.2 x 5.8 x 7.0 [สเปก Vishay TCRT5000] ระยะทำงาน 0.2–15 mm, ดีสุด 2.5 mm [สเปก]
# ทำไมตัวเปล่า ไม่ใช่โมดูล LM393: ที่ว่างมุมหน้ามีแค่ x 26–34 / 214–224, y 3–13 (job 122) โมดูลกว้าง ~14 ยาว ~32 ไม่พอ;
#   ต่อเข้า ADC ESP32 ตรง (R 220 Ω LED, R 10 kΩ pull-up) ตั้ง threshold ในโปรแกรม ปรับตามกระเบื้องเงาได้
# ความสูง: ผิวเซนเซอร์ z −2 = สูงจากพื้น 8 mm (ลูกบาศก์ขยะ 5 mm ลอดได้ เหลือ 3 mm ไม่ดันขยะ) อยู่ในระยะทำงาน 0.2–15
#   ตัวเซนเซอร์ z −2..5 ในรูทะลุพื้น (หนา 5) + ปลอกยื่นใต้พื้น 2 mm หนา 1.2 รอบตัว; ขาออกด้านบน z 5
# ตำแหน่ง: ซ้าย (30, 7.6), ขวา (220, 7.6) แกนยาวตาม y; ขาอยู่ y 3.8–11.4 (เลี่ยงซี่หน้า y 0–3 z 5–15)
#   เลี่ยง: กระโปรง x ≤ 25 / ≥ 225, ฝาแปรง x 40–210, ที่ยึดหัวแปรง x ≥ 34.5 (y ≥ 11.5), ที่ยึด N20 y ≥ 13, ถาด y ≥ 37.8
# หน้าที่ [จากการวิเคราะห์ 2026-11-25]: ตัวสำรองสุดท้ายกันล้ำเทป + ตั้งมุมหัวเมื่อเข้าหาเทปช้า ๆ
#   (เซนเซอร์ใต้ตัวเห็นเทปได้ก็ต่อเมื่ออยู่เหนือเทปแล้ว → ตัวหลักที่เห็นเทปล่วงหน้าคือกล้อง Pan-Tilt ก้มมองหน้า)
# ยึด: สวมแน่น (เผื่อข้างละ 0.1) [สมมติ: ปรับตามชิ้นทดสอบ] + กาวร้อนจากด้านบน
import traceback
import adsk.core
import adsk.fusion

TAG = 'front_ir_v1'
SENS = (5.8, 10.2, 7.0)          # x, y, สูง
PTS = [('LEFT', 30.0, 7.6), ('RIGHT', 220.0, 7.6)]
Z_FACE, FLOOR_T = -2.0, 5.0
FIT, WALL = 0.1, 1.2


def run(context):
    ui = None
    app = adsk.core.Application.get()
    ui = app.userInterface
    design = adsk.fusion.Design.cast(app.activeProduct)
    root = design.rootComponent
    tl = design.timeline
    start = tl.markerPosition
    msg = []
    try:
        if design.attributes.itemByName('autoDrommate', TAG):
            globals()['LAST_MSG'] = 'ทำไปแล้ว (ข้าม)'
            return
        tbm = adsk.fusion.TemporaryBRepManager.get()
        FO = adsk.fusion.FeatureOperations
        M = lambda x, y, z: adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)

        def box(x0, y0, z0, x1, y1, z1):
            obb = adsk.core.OrientedBoundingBox3D.create(
                M((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), adsk.core.Vector3D.create(1, 0, 0), adsk.core.Vector3D.create(0, 1, 0),
                abs(x1 - x0) / 10.0, abs(y1 - y0) / 10.0, abs(z1 - z0) / 10.0)
            return tbm.createBox(obb)

        cA = bA = None
        for occ in root.allOccurrences:
            b = occ.component.bRepBodies.itemByName('Floor_A')
            if b:
                cA, bA = occ.component, b
        if bA is None:
            raise RuntimeError('ไม่พบ Floor_A')

        def combine(solids, op, label):
            bf = cA.features.baseFeatures.add()
            bf.startEdit()
            try:
                for i, s in enumerate(solids):
                    cA.bRepBodies.add(s, bf).name = '%s tool %d' % (label, i)
            finally:
                bf.finishEdit()
            col = adsk.core.ObjectCollection.create()
            for i in range(bf.bodies.count):
                col.add(bf.bodies.item(i))
            tgt = cA.bRepBodies.itemByName('Floor_A')
            v0 = tgt.volume
            ci = cA.features.combineFeatures.createInput(tgt, col)
            ci.operation = op
            ci.isKeepToolBodies = False
            cA.features.combineFeatures.add(ci)
            msg.append('Floor_A: %s %+.0f mm3' % (label, (cA.bRepBodies.itemByName('Floor_A').volume - v0) * 1000))

        hx, hy = SENS[0] / 2 + FIT, SENS[1] / 2 + FIT
        bosses, pockets, dummies = [], [], []
        for (nm, x, y) in PTS:
            bosses.append(box(x - hx - WALL, y - hy - WALL, Z_FACE, x + hx + WALL, y + hy + WALL, 0.01))
            pockets.append(box(x - hx, y - hy, Z_FACE - 0.1, x + hx, y + hy, FLOOR_T + 0.1))
            dummies.append(('TCRT5000 IR tape sensor FRONT %s (bare 5.8x10.2x7)' % nm,
                            box(x - SENS[0] / 2, y - SENS[1] / 2, Z_FACE, x + SENS[0] / 2, y + SENS[1] / 2, Z_FACE + SENS[2])))
        combine(bosses, FO.JoinFeatureOperation, 'ปลอก IR ใต้พื้น')
        combine(pockets, FO.CutFeatureOperation, 'รู IR')

        occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        c = occ.component
        c.name = 'IR sensors (dummy): TCRT5000 x2'
        bf = c.features.baseFeatures.add()
        bf.startEdit()
        try:
            for (n, s) in dummies:
                c.bRepBodies.add(s, bf).name = n
        finally:
            bf.finishEdit()
        ap = design.appearances.itemByName('AD stand-in (not a made part)')
        for i in range(c.bRepBodies.count):
            if ap:
                c.bRepBodies.item(i).appearance = ap
        try:
            occ.isGrounded = True
        except Exception:
            pass
        msg.append('IR 2 ตัว ผิวเซนเซอร์ z %.1f (สูงจากพื้น %.1f mm)' % (Z_FACE, Z_FACE + 10))
        design.attributes.add('autoDrommate', TAG, '1')
        globals()['LAST_MSG'] = '\n'.join(msg)
        if not globals().get('BRIDGE'):
            ui.messageBox('\n'.join(msg))
    except Exception:
        err = traceback.format_exc()
        try:
            tl.markerPosition = start
            tl.deleteAllAfterMarker()
            err += '\n[ย้อน timeline กลับ %d แล้ว]' % start
        except Exception:
            err += '\n[ย้อน timeline ไม่สำเร็จ]\n' + traceback.format_exc()
        globals()['LAST_MSG'] = '\n'.join(msg) + '\n' + err
        if globals().get('BRIDGE'):
            raise RuntimeError(globals()['LAST_MSG'])
        if ui:
            ui.messageBox('ผิดพลาด:\n' + err)
