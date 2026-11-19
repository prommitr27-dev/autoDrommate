# autoDrommate — กระโปรงล่าง + ฝาแบตท้าย + ที่ยึด ToF 4 ตัว (09 รอบ 2, 08 §2)
# ชิ้นพิมพ์ 5 ชิ้น: Skirt_FL, Skirt_FR, Skirt_RL, Skirt_RR (แผงข้างนอกขอบพื้น x 22.6–25 / 225–227.4 + หน้า/ท้ายวางบนพื้น) และ Battery_Door
#  - ด้านข้างอยู่นอกขอบพื้นได้ เพราะความกว้างรวมถูกกำหนดโดยล้อ (x 4–246) อยู่แล้ว; หน้า/ท้ายวางบนพื้น (ไม่ยื่นเกิน y 0 / 250)
#  - เว้นช่องล้อ y 72–148 (ยาง y 76–144); หน้าเว้นช่องแปรง x 43.5–206.5 (ซี่หน้าเริ่ม x 44)
#  - ขวาหน้ามีโป่งครอบตัวยึด N20 ที่ยื่นถึง x 232 (y 20.8–39.2, z ≤ 18.2)
# ยึด: หูใต้ชั้นบน z 40–45 ข้างละ 2 หูต่อชิ้น, M3x10 หัวจมจากบนชั้นบน (หัวเรียบใต้ผนังฝา) + น็อตในร่องเสียบข้างในหู (กว้าง 5.8 > AF 5.5 กันหมุน)
#  - ตำแหน่งหูเลี่ยงเสา (32,60) (218,60) (45,235) (205,235), หลุมแม่เหล็กฝา, รู Pi
# ฝาแบต: แผ่น 123.6 x 29.6 หนา 4 ที่ท้าย (y 246–250) ทับบ่า (rebate) ของชิ้นท้ายซ้าย/ขวา, แม่เหล็ก Ø6 x 3 [สมมติ] 2 คู่, ช่องนิ้ว 20 x 8
#  - ช่องเปิด x 69–181 z 15–45 = ช่องแบต (ผนังนำ x 69–181, แท่น z 15) → ดึงแบตออกทาง +y ได้โดยไม่ยกฝาบน (R-F16)
# ToF VL53L1X บอร์ดขนาด Pololu 3415: 17.8 x 12.7, รู Ø2.2 x2 ห่าง 12.7 ห่างขอบ 2.5 [สเปก Pololu]; ศูนย์บอร์ด z 30.5 (สูงจากดิน 40.5)
#  - หน้า 2: (34.5, หน้า) (215.75, หน้า); ข้างขวา 2: y 47.5 และ 235 (ห่าง 187.5) ; ช่องมอง 12 x 7 [สมมติ ตำแหน่งชิปกลางบอร์ด]
#  - M2x10 จากด้านนอก + เสารอง 3 + น็อตหลังบอร์ด
import traceback
import adsk.core
import adsk.fusion

H0, H1, T = 0.0, 45.0, 2.4
FLOOR_T, DECK_Z, DECK_T = 5.0, 45.0, 4.0
RIB_TOP = 15.0   # v1.1: ซี่หน้าพื้น A (y 0–3, z 5–15) ยาวตลอดความกว้าง → แผงหน้าวางบนซี่ (v1 ชน 444 mm³ ต่อข้าง)
TAB_Z0 = 40.0
TABS = {'Skirt_FL': [(28.0, 25.0), (28.0, 49.0)], 'Skirt_FR': [(222.0, 25.0), (222.0, 49.0)],
        'Skirt_RL': [(28.0, 165.0), (28.0, 225.0)], 'Skirt_RR': [(222.0, 185.0), (222.0, 228.0)]}
TOF_ZC, TOF_W, TOF_H, TOF_HOLE, TOF_SP = 30.5, 17.8, 12.7, 2.2, 12.7
MAG_D, MAG_Z = 6.2, 30.0


def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        design = adsk.fusion.Design.cast(app.activeProduct)
        root = design.rootComponent
        M = lambda x, y, z: adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)
        VR = adsk.core.ValueInput.createByReal
        FO = adsk.fusion.FeatureOperations
        POS = adsk.fusion.ExtentDirections.PositiveExtentDirection
        tb = adsk.fusion.TemporaryBRepManager.get()
        UNI = adsk.fusion.BooleanTypes.UnionBooleanType
        DIF = adsk.fusion.BooleanTypes.DifferenceBooleanType

        def box(x0, y0, z0, x1, y1, z1):
            obb = adsk.core.OrientedBoundingBox3D.create(
                M((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), adsk.core.Vector3D.create(1, 0, 0), adsk.core.Vector3D.create(0, 1, 0),
                abs(x1 - x0) / 10.0, abs(y1 - y0) / 10.0, abs(z1 - z0) / 10.0)
            return tb.createBox(obb)

        def cyl(p0, p1, d):
            return tb.createCylinderOrCone(M(*p0), d / 20.0, M(*p1), d / 20.0)

        def U(a, *bs):
            for b in bs:
                tb.booleanOperation(a, b, UNI)
            return a

        def D(a, *bs):
            for b in bs:
                tb.booleanOperation(a, b, DIF)
            return a

        def add_part(name, solids_named):
            occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
            c = occ.component
            c.name = name
            bf = c.features.baseFeatures.add()
            bf.startEdit()
            try:
                for (n, s) in solids_named:
                    c.bRepBodies.add(s, bf).name = n
            finally:
                bf.finishEdit()
            try:
                occ.isGrounded = True
            except Exception:
                pass
            return occ

        removed = []
        for occ in [o for o in root.occurrences]:
            cn = occ.component.name
            if cn.startswith('Skirt_') or cn.startswith('Battery_Door') or cn.startswith('Skirt parts (dummy)'):
                removed.append(cn)
                occ.deleteMe()

        def tabs(piece, name):
            for (x, y) in TABS[name]:
                left = x < 125
                tx0, tx1 = (25.0, 31.0) if left else (219.0, 225.0)
                U(piece, box(tx0, y - 5.0, TAB_Z0, tx1, y + 5.0, H1))
                D(piece, cyl((x, y, TAB_Z0 - 1), (x, y, H1 + 1), 3.2))
                nx0, nx1 = (x - 3.2, 32.0) if left else (218.0, x + 3.2)        # ร่องน็อตเปิดเข้าด้านใน
                D(piece, box(nx0, y - 2.9, TAB_Z0 - 0.01, nx1, y + 2.9, TAB_Z0 + 2.6))

        dummies = []

        def tof_front(piece, xc, yface):           # บอร์ดหลังแผงหน้า (แผง y 0–2.4) มองไป −y
            zh = TOF_ZC + TOF_H / 2 - 2.5
            D(piece, box(xc - 6, -1, TOF_ZC - 3.5, xc + 6, yface + 1, TOF_ZC + 3.5))
            for dx in (-TOF_SP / 2, TOF_SP / 2):
                U(piece, cyl((xc + dx, yface - 0.01, zh), (xc + dx, yface + 3, zh), 5.0))
                D(piece, cyl((xc + dx, -1, zh), (xc + dx, yface + 4, zh), TOF_HOLE))
            dummies.append(('ToF VL53L1X front x%.0f' % xc, box(xc - TOF_W / 2, yface + 3, TOF_ZC - TOF_H / 2, xc + TOF_W / 2, yface + 4.6, TOF_ZC + TOF_H / 2)))

        def tof_right(piece, yc):                  # บอร์ดในแผงขวา (ผิวใน x 225) มองไป +x
            zh = TOF_ZC + TOF_H / 2 - 2.5
            D(piece, box(224, yc - 6, TOF_ZC - 3.5, 228.4, yc + 6, TOF_ZC + 3.5))
            for dy in (-TOF_SP / 2, TOF_SP / 2):
                U(piece, cyl((225.01, yc + dy, zh), (222.0, yc + dy, zh), 5.0))
                D(piece, cyl((228.4, yc + dy, zh), (221.0, yc + dy, zh), TOF_HOLE))
            dummies.append(('ToF VL53L1X right y%.0f' % yc, box(220.4, yc - TOF_W / 2, TOF_ZC - TOF_H / 2, 222.0, yc + TOF_W / 2, TOF_ZC + TOF_H / 2)))

        # --- หน้าซ้าย
        fl = U(box(22.6, 0.0, H0, 25.0, 72.0, H1), box(25.0, 0.0, RIB_TOP, 43.5, T, H1))
        tabs(fl, 'Skirt_FL')
        tof_front(fl, 34.5, T)
        # --- หน้าขวา (+ โป่งครอบ N20)
        fr = U(box(225.0, 0.0, H0, 227.4, 72.0, H1), box(206.5, 0.0, RIB_TOP, 225.0, T, H1), box(225.0, 17.8, H0, 235.4, 42.2, 21.2))
        D(fr, box(224.99, 19.8, H0 - 1, 233.0, 40.2, 20.2))
        tabs(fr, 'Skirt_FR')
        tof_front(fr, 215.75, T)
        tof_right(fr, 47.5)
        # --- ท้ายซ้าย / ท้ายขวา (มีบ่ารับฝาแบต)
        rl = U(box(22.6, 148.0, H0, 25.0, 250.0, H1), box(25.0, 247.6, FLOOR_T, 63.0, 250.0, H1),
               box(61.0, 242.4, FLOOR_T, 69.0, 246.0, H1), box(61.0, 242.4, FLOOR_T, 63.0, 247.61, H1))
        tabs(rl, 'Skirt_RL')
        rr = U(box(225.0, 148.0, H0, 227.4, 250.0, H1), box(187.0, 247.6, FLOOR_T, 225.0, 250.0, H1),
               box(181.0, 242.4, FLOOR_T, 189.0, 246.0, H1), box(187.0, 242.4, FLOOR_T, 189.0, 247.61, H1))
        tabs(rr, 'Skirt_RR')
        tof_right(rr, 235.0)
        # --- ฝาแบต
        door = box(63.2, 246.0, 15.2, 186.8, 250.0, 44.8)
        D(door, box(115.0, 245.0, 25.0, 135.0, 251.0, 33.0))
        for (piece, x) in ((rl, 66.0), (rr, 184.0)):
            D(door, cyl((x, 245.9, MAG_Z), (x, 249.1, MAG_Z), MAG_D))
            D(piece, cyl((x, 242.9, MAG_Z), (x, 246.1, MAG_Z), MAG_D))
            dummies.append(('magnet door x%.0f' % x, cyl((x, 246.0, MAG_Z), (x, 249.0, MAG_Z), 6.0)))
            dummies.append(('magnet skirt x%.0f' % x, cyl((x, 243.0, MAG_Z), (x, 246.0, MAG_Z), 6.0)))

        for (n, p) in (('Skirt_FL', fl), ('Skirt_FR', fr), ('Skirt_RL', rl), ('Skirt_RR', rr)):
            add_part(n + ' v1', [(n, p)])
        add_part('Battery_Door v1', [('Battery_Door', door)])
        add_part('Skirt parts (dummy)', dummies)

        # --- รูหัวจมในชั้นบนสำหรับหู
        def deck_holes(bname, pts):
            for occ in root.allOccurrences:
                b = occ.component.bRepBodies.itemByName(bname)
                if b:
                    c = occ.component
                    break
            else:
                raise RuntimeError('ไม่พบ ' + bname)
            if c.sketches.itemByName('skirt tab holes') is not None:
                return
            for (nm, z, h, d, taper) in (('skirt tab holes', DECK_Z, DECK_T, 3.2, None), ('skirt tab countersinks', DECK_Z + DECK_T - 1.5, 1.5, 3.2, 0.785398)):
                pi = c.constructionPlanes.createInput()
                pi.setByOffset(c.xYConstructionPlane, VR(z / 10.0))
                sk = c.sketches.add(c.constructionPlanes.add(pi))
                sk.name = nm
                for (x, y) in pts:
                    sk.sketchCurves.sketchCircles.addByCenterRadius(sk.modelToSketchSpace(M(x, y, z)), d / 20.0)
                col = adsk.core.ObjectCollection.create()
                for i in range(sk.profiles.count):
                    col.add(sk.profiles.item(i))
                ei = c.features.extrudeFeatures.createInput(col, FO.CutFeatureOperation)
                dd = adsk.fusion.DistanceExtentDefinition.create(VR(h / 10.0))
                if taper is None:
                    ei.setOneSideExtent(dd, POS)
                else:
                    ei.setOneSideExtent(dd, POS, VR(taper))
                ei.participantBodies = [b]
                c.features.extrudeFeatures.add(ei)
        allp = [p for k in TABS for p in TABS[k]]
        deck_holes('Deck_Front', [p for p in allp if p[1] < 120])
        deck_holes('Deck_Rear', [p for p in allp if p[1] >= 120])
        try:
            design.activateRootComponent()
        except Exception:
            pass
        if not globals().get('BRIDGE'):
            ui.messageBox('เพิ่มกระโปรงล่าง 4 ชิ้น + ฝาแบต + ToF 4 ตัวแล้ว\nลบรุ่นก่อน: %s' % (', '.join(removed) or '-'))
    except Exception:
        if ui:
            ui.messageBox('ผิดพลาด:\n{}'.format(traceback.format_exc()))
