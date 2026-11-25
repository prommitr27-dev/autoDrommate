# autoDrommate — ToF ข้างติดต่ำ ซ้าย + ขวา (หามิเตอร์น้ำที่สูง 5 cm, Joo 2026-11-25 "เริ่มทำแบบได้เลย")
# ToF VL53L1X บอร์ดขนาด Pololu 3415 17.8 x 12.7, รู Ø2.2 x2 ห่าง 12.7 ห่างขอบ 2.5 [สเปก Pololu] — ถ้าบอร์ดที่ซื้อ (เช่น TOF400C) ต่าง ต้องแก้ที่ยึด
# ศูนย์ ToF z 17.5 = สูงจากพื้น 27.5 mm (กล่องมิเตอร์สูง ~50 → ลำแสง ROI 4x4 ±~13 mm ตกบนตัวกล่องทั้งหมด)
# ตำแหน่ง y 168 ทั้งสองข้าง (หลังล้อ): หน้าล้อไม่มีที่ — ช่วง y 47–56.8 ระหว่างตัวยึด N20 (y ≤ 47) กับเสา (32,60)/(218,60) (y ≥ 56.8)
#   แคบ 9.8 < บอร์ด 12.7; หลังล้อ y 159–177 ว่าง: ซุ้มล้อ/ยาง จบ y ≤ 153.3, เสา (45,150)/(205,150) ถึง y 153.2 x 41.8–48.2 / 201.8–208.2,
#   พื้น B / ราวแท่นแบต เริ่ม y 180–189, หูกระโปรง (28,165) (222,185) อยู่ z 45–50
#   ToF อยู่หลังแกนกล้อง (~y 77) 91 mm → ขั้นตอน: IR หน้าเห็นเทปขาดก่อน → วิ่งต่อจน ToF ข้างเห็นกล่อง → หมุนกล้องเยื้องไปหลังข้างถ่าย
# ช่องมอง 12 x 7 ในผนังกระโปรง RL (x 22.6–25) / RR (x 225–227.4); เสารอง Ø5 สูง 3 + M2x10 จากด้านนอก + น็อตหลังบอร์ด
# อุดช่อง ToF เดิมที่ไม่ใช้แล้ว (ขวา y 47.5 และขวา y 235 ที่ z 32–39 หลังยกชั้น) ไม่ให้เห็นข้างใน
import traceback
import adsk.core
import adsk.fusion

TAG = 'side_tof_low_v1'
YC, ZC = 168.0, 17.5
TOF_W, TOF_H, TOF_HOLE, TOF_SP = 17.8, 12.7, 2.2, 12.7
OLD = [('Skirt_FR', 47.5), ('Skirt_RR', 235.0)]
OLD_ZC = 35.5          # 30.5 + ยก 5 (job 116)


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
        UNI = adsk.fusion.BooleanTypes.UnionBooleanType
        DIF = adsk.fusion.BooleanTypes.DifferenceBooleanType
        M = lambda x, y, z: adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)

        def box(x0, y0, z0, x1, y1, z1):
            obb = adsk.core.OrientedBoundingBox3D.create(
                M((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), adsk.core.Vector3D.create(1, 0, 0), adsk.core.Vector3D.create(0, 1, 0),
                abs(x1 - x0) / 10.0, abs(y1 - y0) / 10.0, abs(z1 - z0) / 10.0)
            return tbm.createBox(obb)

        def cyl(p0, p1, d):
            return tbm.createCylinderOrCone(M(*p0), d / 20.0, M(*p1), d / 20.0)

        def U(a, *bs):
            for b in bs:
                if not tbm.booleanOperation(a, b, UNI):
                    raise RuntimeError('union ไม่สำเร็จ')
            return a

        def D(a, *bs):
            for b in bs:
                tbm.booleanOperation(a, b, DIF)
            return a

        def find(name):
            for occ in root.allOccurrences:
                b = occ.component.bRepBodies.itemByName(name)
                if b:
                    return occ.component, b
            raise RuntimeError('ไม่พบ body ' + name)

        def replace(c, old, tmp):
            nm, ap, mat = old.name, None, None
            try:
                ap, mat = old.appearance, old.material
            except Exception:
                pass
            bf = c.features.baseFeatures.add()
            bf.startEdit()
            try:
                c.bRepBodies.add(tmp, bf)
            finally:
                bf.finishEdit()
            nb = bf.bodies.item(bf.bodies.count - 1)
            c.features.removeFeatures.add(old)
            nb.name = nm
            for (attr, v) in (('material', mat), ('appearance', ap)):
                if v is not None:
                    try:
                        setattr(nb, attr, v)
                    except Exception:
                        pass
            return nb

        def vol(b):
            return b.volume * 1000.0

        zh = ZC + TOF_H / 2 - 2.5
        edits = {}   # body name -> temp body

        def tmp_of(bn):
            if bn not in edits:
                c, b = find(bn)
                edits[bn] = (c, b, tbm.copy(b))
            return edits[bn][2]

        # ขวา: ผนัง x 225–227.4 ผิวใน 225 บอร์ดอยู่ x 220.4–222
        t = tmp_of('Skirt_RR')
        D(t, box(224.0, YC - 6, ZC - 3.5, 228.4, YC + 6, ZC + 3.5))
        for dy in (-TOF_SP / 2, TOF_SP / 2):
            U(t, cyl((225.01, YC + dy, zh), (222.0, YC + dy, zh), 5.0))
            D(t, cyl((228.4, YC + dy, zh), (221.0, YC + dy, zh), TOF_HOLE))
        # ซ้าย: ผนัง x 22.6–25 ผิวใน 25 บอร์ดอยู่ x 28–29.6
        t = tmp_of('Skirt_RL')
        D(t, box(21.6, YC - 6, ZC - 3.5, 26.0, YC + 6, ZC + 3.5))
        for dy in (-TOF_SP / 2, TOF_SP / 2):
            U(t, cyl((24.99, YC + dy, zh), (28.0, YC + dy, zh), 5.0))
            D(t, cyl((21.6, YC + dy, zh), (29.0, YC + dy, zh), TOF_HOLE))
        # อุดช่องเดิม (เฉพาะความหนาผนัง x 225–227.4)
        ozh = OLD_ZC + TOF_H / 2 - 2.5
        for (bn, yc) in OLD:
            t = tmp_of(bn)
            U(t, box(224.99, yc - 6.05, OLD_ZC - 3.55, 227.4, yc + 6.05, OLD_ZC + 3.55))
            for dy in (-TOF_SP / 2, TOF_SP / 2):
                U(t, cyl((224.99, yc + dy, ozh), (227.4, yc + dy, ozh), 2.4))
        for bn, (c, b, t) in edits.items():
            v0 = vol(b)
            nb = replace(c, b, t)
            msg.append('%s: %.0f → %.0f mm3' % (bn, v0, vol(nb)))

        # ของจำลอง
        sp = None
        for occ in root.occurrences:
            if occ.component.name.startswith('Skirt parts (dummy)'):
                sp = occ.component
        if sp is None:
            raise RuntimeError('ไม่พบ Skirt parts (dummy)')
        for i in range(sp.bRepBodies.count - 1, -1, -1):
            b = sp.bRepBodies.item(i)
            if b.name.startswith('ToF VL53L1X right y48'):
                sp.features.removeFeatures.add(b)
                msg.append('ลบ dummy ' + b.name)
        bf = sp.features.baseFeatures.add()
        bf.startEdit()
        try:
            sp.bRepBodies.add(box(220.4, YC - TOF_W / 2, ZC - TOF_H / 2, 222.0, YC + TOF_W / 2, ZC + TOF_H / 2), bf).name = \
                'ToF VL53L1X side RIGHT low y168 (finds water meter)'
            sp.bRepBodies.add(box(28.0, YC - TOF_W / 2, ZC - TOF_H / 2, 29.6, YC + TOF_W / 2, ZC + TOF_H / 2), bf).name = \
                'ToF VL53L1X side LEFT low y168 (finds water meter)'
        finally:
            bf.finishEdit()
        ap = design.appearances.itemByName('AD stand-in (not a made part)')
        if ap:
            for i in range(bf.bodies.count):
                bf.bodies.item(i).appearance = ap
        msg.append('ToF ข้างติดต่ำ 2 ตัว ศูนย์ z %.1f (สูงจากพื้น %.1f) y %.0f' % (ZC, ZC + 10, YC))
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
