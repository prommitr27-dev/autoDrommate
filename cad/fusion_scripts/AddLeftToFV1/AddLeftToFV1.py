# autoDrommate — ToF VL53L1X ด้านซ้าย 2 ตัว สมมาตรกับด้านขวา (2026-11-23, Joo ถามทำไมใส่ข้างเดียว) รันซ้ำได้
# เหตุผล: กวาดแถวไป-กลับ ขากลับผนังอยู่ซ้าย และมิเตอร์น้ำ 2 ใน 3 จุดอยู่ผนังซ้าย [SPEC p4] → วัดมุมกับผนังได้ทั้งสองฝั่ง ไม่ต้องหมุนกลับตัว
# เรขาคณิต = กระจกของ tof_right ใน AddSkirtV1 (x → 250 − x): ช่องมอง 12 x 7 ทะลุแผงข้าง (x 22.6–25), เสารอง Ø5 x 3 ด้านใน,
#   รู M2 Ø2.2 ห่าง 12.7, บอร์ด 17.8 x 12.7 [สเปก Pololu 3415] ที่ x 28–29.6, ศูนย์ z 30.5 (สูงจากดิน 40.5); y 47.5 (Skirt_FL) และ 235 (Skirt_RL)
# ใต้/ข้าง: เสาทองเหลือง (32,60) ห่างขอบบอร์ด 0.4 mm เท่ากับฝั่งขวาที่มีอยู่แล้ว [จริง Fusion ฝั่งขวาไม่ชน]
import traceback
import adsk.core
import adsk.fusion

TOF_ZC, TOF_W, TOF_H, TOF_HOLE, TOF_SP = 30.5, 17.8, 12.7, 2.2, 12.7
SENS = [('Skirt_FL', 47.5), ('Skirt_RL', 235.0)]
TAG = 'left_tof_v1'


def M(x, y, z):
    return adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)


def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        design = adsk.fusion.Design.cast(app.activeProduct)
        root = design.rootComponent
        tbm = adsk.fusion.TemporaryBRepManager.get()
        FO = adsk.fusion.FeatureOperations
        UNI = adsk.fusion.BooleanTypes.UnionBooleanType
        msg = []

        def box(x0, y0, z0, x1, y1, z1):
            ctr = adsk.core.Point3D.create((x0 + x1) / 20.0, -(y0 + y1) / 20.0, (z0 + z1) / 20.0)
            return tbm.createBox(adsk.core.OrientedBoundingBox3D.create(ctr, adsk.core.Vector3D.create(1, 0, 0),
                                 adsk.core.Vector3D.create(0, 1, 0), (x1 - x0) / 10.0, (y1 - y0) / 10.0, (z1 - z0) / 10.0))

        def cylx(x0, x1, y, z, d):
            return tbm.createCylinderOrCone(M(x0, y, z), d / 20.0, M(x1, y, z), d / 20.0)

        def combine(c, target_name, solid, op, label):
            bf = c.features.baseFeatures.add()
            bf.startEdit()
            try:
                c.bRepBodies.add(solid, bf).name = label
            finally:
                bf.finishEdit()
            col = adsk.core.ObjectCollection.create()
            col.add(c.bRepBodies.itemByName(label))
            ci = c.features.combineFeatures.createInput(c.bRepBodies.itemByName(target_name), col)
            ci.operation = op
            c.features.combineFeatures.add(ci)

        dummies = []
        for (name, yc) in SENS:
            c = None
            for occ in root.allOccurrences:
                if occ.component.bRepBodies.itemByName(name):
                    c = occ.component
                    break
            if c is None:
                raise RuntimeError('ไม่พบ ' + name)
            zh = TOF_ZC + TOF_H / 2 - 2.5
            dummies.append(('ToF VL53L1X left y%.0f' % yc, box(28.0, yc - TOF_W / 2, TOF_ZC - TOF_H / 2, 29.6, yc + TOF_W / 2, TOF_ZC + TOF_H / 2)))
            if c.attributes.itemByName('autoDrommate', TAG):
                msg.append('%s: ทำไปแล้ว (ข้าม)' % name)
                continue
            v0 = c.bRepBodies.itemByName(name).volume
            posts = None
            for dy in (-TOF_SP / 2, TOF_SP / 2):
                p = cylx(24.99, 28.0, yc + dy, zh, 5.0)
                if posts is None:
                    posts = p
                else:
                    tbm.booleanOperation(posts, p, UNI)
            combine(c, name, posts, FO.JoinFeatureOperation, 'left tof posts tool')
            cut = box(21.6, yc - 6, TOF_ZC - 3.5, 26.0, yc + 6, TOF_ZC + 3.5)
            for dy in (-TOF_SP / 2, TOF_SP / 2):
                tbm.booleanOperation(cut, cylx(21.6, 29.0, yc + dy, zh, TOF_HOLE), UNI)
            combine(c, name, cut, FO.CutFeatureOperation, 'left tof cut tool')
            c.attributes.add('autoDrommate', TAG, '1')
            b2 = c.bRepBodies.itemByName(name)
            msg.append('%s: ToF ซ้าย y %.1f เนื้อเปลี่ยน %+.0f mm3, bodies %d' % (name, yc, (b2.volume - v0) * 1000.0, c.bRepBodies.count))

        dname = 'Skirt parts (dummy) left ToF'
        for occ in list(root.occurrences):
            if occ.component.name == dname:
                occ.deleteMe()
        occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        dc = occ.component
        dc.name = dname
        bf = dc.features.baseFeatures.add()
        bf.startEdit()
        try:
            for (n, s) in dummies:
                dc.bRepBodies.add(s, bf).name = n
        finally:
            bf.finishEdit()
        msg.append('ชิ้นจำลอง ToF ซ้าย 2 ตัว')
        globals()['LAST_MSG'] = '\n'.join(msg)
        if not globals().get('BRIDGE'):
            ui.messageBox('\n'.join(msg))
    except Exception:
        if globals().get('BRIDGE'):
            raise
        if ui:
            ui.messageBox('ผิดพลาด:\n{}'.format(traceback.format_exc()))
