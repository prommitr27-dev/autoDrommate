# autoDrommate — แท่นติด IMU BNO055 ด้วยเทปโฟมสองหน้า แทนรูน็อตของ BNO085 (2026-11-25)
# เหตุผล: บอร์ด BNO055 แต่ละยี่ห้อขนาด/รูไม่เท่ากัน และไม่มี drawing ของบอร์ดจีน (GY-BNO055) —
#   Adafruit 2472: 20 x 27 รูห่าง 20 x 12 [สเปก ผู้ขาย]; DFRobot SEN0374: 19 x 21 รูห่าง 16 [สเปก DFRobot]; GY-BNO055: ผู้ขายบอก 12 x 20 [ไม่ยืนยัน]
#   → ไม่ผูกกับรู: แท่นเรียบ + ขอบกั้น ใส่บอร์ดได้ทุกขนาด ≤ 28 x 22, ติดเทปโฟม (ทำแบบนี้กันทั่วไปกับ IMU/flight controller เพื่อลดการสั่น)
# ตำแหน่งเดิม (125,112) กึ่งกลางหุ่นบนแนวเพลา — ตอนหมุนอยู่กับที่ ความเร่งสู่ศูนย์กลางที่ IMU ≈ 0
# แท่น 31 x 25 z 5–10 (ทับเสา 4 ต้นเดิม), ขอบ 1.5 สูงถึง z 11.5, ลูกศรแกน +x นูน 0.6 บนแท่นนอกพื้นที่บอร์ด
# บอร์ดวาง: แกน x บอร์ด = แกน x หุ่น (ชี้ขวา), เทปโฟมหนา ~1 [สมมติ]
import traceback
import adsk.core
import adsk.fusion

TAG = 'imu_pad_v1'
CX, CY = 125.0, 112.0
IN_X, IN_Y, RIM, RIM_H = 28.0, 22.0, 1.5, 1.5
PAD_Z0, PAD_Z1 = 4.99, 10.0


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
        UNI = adsk.fusion.BooleanTypes.UnionBooleanType
        DIF = adsk.fusion.BooleanTypes.DifferenceBooleanType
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
        ox, oy = IN_X / 2 + RIM, IN_Y / 2 + RIM
        pad = box(CX - ox, CY - oy, PAD_Z0, CX + ox, CY + oy, PAD_Z1)
        rim = box(CX - ox, CY - oy, PAD_Z1 - 0.01, CX + ox, CY + oy, PAD_Z1 + RIM_H)
        tbm.booleanOperation(rim, box(CX - IN_X / 2, CY - IN_Y / 2, PAD_Z1 - 1, CX + IN_X / 2, CY + IN_Y / 2, PAD_Z1 + RIM_H + 1), DIF)
        tbm.booleanOperation(pad, rim, UNI)
        # ลูกศร +x บนขอบหน้า (y เล็ก) ของขอบกั้น: สามเหลี่ยมประมาณด้วยกล่องไล่ขั้น
        for i in range(3):   # ไล่ความกว้าง 0.9 / 0.6 / 0.3 (i = 3 จะกว้าง 0 → createBox error ใน job 124)
            tbm.booleanOperation(pad, box(CX + 4 + i * 1.5, CY - oy + 0.3 + i * 0.15, PAD_Z1 + RIM_H - 0.01,
                                          CX + 5.5 + i * 1.5, CY - oy + 1.2 - i * 0.15, PAD_Z1 + RIM_H + 0.6), UNI)
        tbm.booleanOperation(pad, box(CX - 6, CY - oy + 0.6, PAD_Z1 + RIM_H - 0.01, CX + 4, CY - oy + 0.9, PAD_Z1 + RIM_H + 0.6), UNI)

        bf = cA.features.baseFeatures.add()
        bf.startEdit()
        try:
            cA.bRepBodies.add(pad, bf).name = 'imu pad tool'
        finally:
            bf.finishEdit()
        col = adsk.core.ObjectCollection.create()
        col.add(bf.bodies.item(0))
        v0 = bA.volume
        ci = cA.features.combineFeatures.createInput(cA.bRepBodies.itemByName('Floor_A'), col)
        ci.operation = FO.JoinFeatureOperation
        ci.isKeepToolBodies = False
        cA.features.combineFeatures.add(ci)
        msg.append('Floor_A: แท่น IMU %+.0f mm3' % ((cA.bRepBodies.itemByName('Floor_A').volume - v0) * 1000))

        # dummy: ลบ BNO085 เดิม ใส่ BNO055 ขนาดใหญ่สุดที่รองรับ (Adafruit 27 x 20) บนเทปโฟม 1 mm
        for occ in [o for o in root.occurrences]:
            if occ.component.name.startswith('IMU BNO085'):
                occ.deleteMe()
                msg.append('ลบ dummy IMU BNO085')
        occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        c = occ.component
        c.name = 'IMU BNO055 board (dummy, largest common size)'
        bf = c.features.baseFeatures.add()
        bf.startEdit()
        try:
            c.bRepBodies.add(box(CX - 13.5, CY - 10, PAD_Z1 + 1, CX + 13.5, CY + 10, PAD_Z1 + 2.6), bf).name = \
                'BNO055 breakout 27x20 (Adafruit size) on 1 mm foam tape'
            c.bRepBodies.add(box(CX - 13.5, CY - 10, PAD_Z1, CX + 13.5, CY + 10, PAD_Z1 + 1), bf).name = 'double-sided foam tape 1 mm'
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
