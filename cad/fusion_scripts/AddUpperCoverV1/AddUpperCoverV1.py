# autoDrommate — ฝาบน v1 (09, Joo เห็นชอบร่าง 2026-11-19) + ย้าย Pi 5 ไป +5 mm ในแกน x
# 0) Pi 5: บอร์ดเดิม x 25–110 ชนผนังฝา (ฝากว้าง 198 = x 26–224 เพื่อพิมพ์บนเตียง 200 ได้) → ย้ายเป็น x 30–115 (ห่างผนังใน 1.6)
#    อุดรู Ø2.7 เดิมใน Deck_Rear แล้วเจาะใหม่ที่ x 33.5 / 91.5
# 1) ฝา: นอก x 26–224, y 10–245 (ตามชั้นบน), z 49–110; ผนัง/หลังคา 2.4 (6 เส้น 0.4); แบ่งหน้า/หลังที่ y 120
#    หน้า 198 x 110 x 61, หลัง 198 x 125 x 61 → พิมพ์ได้ (≤ 200) คว่ำหลังคาลงเตียง
#    ต่อหน้า-หลัง: แผ่นลิ้น 2 แผ่นใต้หลังคา (ติดชิ้นหน้า) ยื่นเข้าใต้หลังคาชิ้นหลัง 8 + M3 หัวจมจากบนหลังคา + น็อตใต้ลิ้น ที่ (60,124) (190,124)
# 2) ยึดกับชั้นบน: แม่เหล็ก Ø8 x 3 [สมมติ ขนาดหาง่าย] 8 คู่ (ฝา 8 + ชั้นบน 8) ฝังในเสาฝา Ø12 + หลุมในชั้นบน Ø8.2 ลึก 3.1 → ยกออกได้ไม่ใช้เครื่องมือ
#    ตำแหน่งเลี่ยง: buck (x 38–90, y ≤ 107), ESP32 (x 158–212, y ≤ 81), บากล้อชั้นบน (y 73–147 ที่ x < 37 / > 213), หัวน็อตเสา, Pi, พัดลม
# 3) บากล้อ: ตัดฝา x < 37 / > 213, y 72–148, z ≤ 62 (ยางสูงถึง z 58 อยู่ x ≤ 33 / ≥ 217 [Fusion]) → เว้น 4
# 4) ช่อง: Pan-Tilt x 93–157 y 70–114 (ผังชั้นบน v4 + เผื่อ 2); หน้าต่าง Brio x 80–170 z 80–101; ช่องลมออกหน้าซ้าย 5 ช่อง 3 x 40;
#    พัดลม 40 ผนังท้ายซ้าย (รู Ø37 + รูน็อต M3 ห่าง 32); ปุ่มฉุกเฉิน Ø22.4 ที่ (200,210) [สมมติ ปุ่ม 22 มม. มาตรฐาน]
# 5) แท่น Brio นำทาง (ติดผนังหน้า): พื้น x 74–176 y 12.4–41.5 z 74–77, กั้นข้าง + กั้นหลัง; Brio 102 x 27 x 26.5 [สเปก Logitech] ที่ z 77–104
#    ใต้แท่น z 74: ESP32/buck ต้องสูงไม่เกิน ~z 72 [สมมติ ต้องวัดของจริง]
import traceback
import adsk.core
import adsk.fusion

X0, X1, Y0, Y1, Z0, Z1, T = 26.0, 224.0, 7.6, 245.0, 49.0, 110.0, 2.4   # v1.1: หน้า y 7.6 (ผิวใน y 10 = ขอบหน้าชั้นบน) — v1 ผิวใน 12.4 ชนราง buck + ESP32 ที่ y 12.0 [Fusion 2026-11-19]
SPLIT_Y = 120.0
DECK_Z, DECK_T = 45.0, 4.0
MAG_D, MAG_H, COL_D = 8.2, 3.1, 12.0
MAGS_F = [(31.0, 17.0), (219.0, 17.0), (70.0, 114.0), (175.0, 114.0)]
MAGS_R = [(31.0, 212.0), (219.0, 165.0), (219.0, 240.0), (31.0, 240.0)]
TABS = [60.0, 190.0]
PI_DX = 5.0
PI_OLD = [(28.5, 153.5), (86.5, 153.5), (28.5, 202.5), (86.5, 202.5)]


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
        INT = adsk.fusion.BooleanTypes.IntersectionBooleanType
        msg = []

        def box(x0, y0, z0, x1, y1, z1):
            obb = adsk.core.OrientedBoundingBox3D.create(
                M((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), adsk.core.Vector3D.create(1, 0, 0), adsk.core.Vector3D.create(0, 1, 0),
                abs(x1 - x0) / 10.0, abs(y1 - y0) / 10.0, abs(z1 - z0) / 10.0)
            return tb.createBox(obb)

        def zcyl(x, y, z0, z1, d):
            return tb.createCylinderOrCone(M(x, y, z0), d / 20.0, M(x, y, z1), d / 20.0)

        def ycyl(x, y0, y1, z, d):
            return tb.createCylinderOrCone(M(x, y0, z), d / 20.0, M(x, y1, z), d / 20.0)

        def find_body(name):
            for occ in root.allOccurrences:
                b = occ.component.bRepBodies.itemByName(name)
                if b:
                    return occ.component, b
            raise RuntimeError('ไม่พบ ' + name)

        def zplane(c, z):
            if z == 0:
                return c.xYConstructionPlane
            pi = c.constructionPlanes.createInput()
            pi.setByOffset(c.xYConstructionPlane, VR(z / 10.0))
            return c.constructionPlanes.add(pi)

        def circles(c, b, name, op, z, h, pts, d, taper=None):
            sk = c.sketches.add(zplane(c, z))
            sk.name = name
            for (x, y) in pts:
                sk.sketchCurves.sketchCircles.addByCenterRadius(sk.modelToSketchSpace(M(x, y, z)), d / 20.0)
            col = adsk.core.ObjectCollection.create()
            for i in range(sk.profiles.count):
                col.add(sk.profiles.item(i))
            ei = c.features.extrudeFeatures.createInput(col, op)
            dd = adsk.fusion.DistanceExtentDefinition.create(VR(h / 10.0))
            if taper is None:
                ei.setOneSideExtent(dd, POS)
            else:
                ei.setOneSideExtent(dd, POS, VR(taper))
            ei.participantBodies = [b]
            c.features.extrudeFeatures.add(ei)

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
            if occ.component.name.startswith('Cover_') or occ.component.name.startswith('Cover parts (dummy)'):
                removed.append(occ.component.name)
                occ.deleteMe()
        msg.append('ลบรุ่นก่อน: ' + (', '.join(removed) or '-'))

        # 0) ย้าย Pi
        rc, rb = find_body('Deck_Rear')
        pi_done = rc.sketches.itemByName('Pi5 M2.5 holes v2 (x+5)') is not None
        if not pi_done:
          circles(rc, rb, 'Pi5 old holes fill', FO.JoinFeatureOperation, DECK_Z, DECK_T, PI_OLD, 2.7)
          circles(rc, rb, 'Pi5 M2.5 holes v2 (x+5)', FO.CutFeatureOperation, DECK_Z, DECK_T, [(x + PI_DX, y) for (x, y) in PI_OLD], 2.7)
        moved = False
        for occ in (root.occurrences if not pi_done else []):
            if occ.component.name.startswith('RPi5 board'):
                g = occ.isGrounded
                occ.isGrounded = False
                m = occ.transform
                m.translation = adsk.core.Vector3D.create(m.translation.x + PI_DX / 10.0, m.translation.y, m.translation.z)
                occ.transform = m
                occ.isGrounded = g
                moved = True
        msg.append('ย้าย Pi +5: ' + ('ทำไปแล้วรอบก่อน (ข้าม)' if pi_done else ('ได้' if moved else 'ไม่พบบอร์ด Pi')))
        if design.snapshots.hasPendingSnapshot:
            design.snapshots.add()

        # 1) เปลือกฝา
        sh = box(X0, Y0, Z0, X1, Y1, Z1)
        tb.booleanOperation(sh, box(X0 + T, Y0 + T, Z0 - 1, X1 - T, Y1 - T, Z1 - T), DIF)
        tb.booleanOperation(sh, box(X0, Y0, DECK_Z, X1, Y0 + T, Z0 + 0.01), UNI)        # ผนังหน้าลงมาบังขอบหน้าชั้นบน (z 45–49)
        for (x, y) in MAGS_F + MAGS_R:
            tb.booleanOperation(sh, zcyl(x, y, Z0, Z1 - T + 0.01, COL_D), UNI)
        # แท่น Brio
        tb.booleanOperation(sh, box(74.0, Y0 + T - 0.01, 74.0, 176.0, 41.5, 77.0), UNI)
        tb.booleanOperation(sh, box(71.6, Y0 + T - 0.01, 74.0, 74.0, 41.5, 90.0), UNI)
        tb.booleanOperation(sh, box(176.0, Y0 + T - 0.01, 74.0, 178.4, 41.5, 90.0), UNI)
        tb.booleanOperation(sh, box(74.0, 39.1, 74.0, 176.0, 41.5, 85.0), UNI)
        # ลิ้นต่อ (ติดชิ้นหน้า → จะแยกทีหลัง)
        tabs = []
        for x in TABS:
            tab = box(x - 6.0, 112.0, Z1 - T - 3.0, x + 6.0, 128.0, Z1 - T)
            tb.booleanOperation(tab, zcyl(x, 124.0, Z1 - T - 4, Z1 + 1, 3.2), DIF)
            tabs.append(tab)
        tb.booleanOperation(sh, box(X0, Y0, DECK_Z, X1, Y1, Z1), INT)
        # ช่องต่าง ๆ
        cuts = [
            box(X0 - 1, 72.0, Z0 - 1, 37.0, 148.0, 62.0), box(213.0, 72.0, Z0 - 1, X1 + 1, 148.0, 62.0),   # บากล้อ
            box(93.0, 70.0, Z1 - T - 1, 157.0, 114.0, Z1 + 1),                                             # Pan-Tilt
            box(80.0, Y0 - 1, 80.0, 170.0, Y0 + T + 1, 101.0),                                             # หน้าต่าง Brio
            ycyl(62.0, Y1 - T - 1, Y1 + 1, 75.0, 37.0),                                                   # พัดลม
            zcyl(200.0, 210.0, Z1 - T - 1, Z1 + 1, 22.4),                                                 # ปุ่มฉุกเฉิน
        ]
        for x in (40.0, 46.0, 52.0, 58.0, 64.0):
            cuts.append(box(x, Y0 - 1, 58.0, x + 3.0, Y0 + T + 1, 98.0))
        for dx in (-16.0, 16.0):
            for dz in (-16.0, 16.0):
                cuts.append(ycyl(62.0 + dx, Y1 - T - 1, Y1 + 1, 75.0 + dz, 3.2))
        for (x, y) in MAGS_F + MAGS_R:
            cuts.append(zcyl(x, y, Z0 - 1, Z0 + MAG_H, MAG_D))
        for x in TABS:
            cuts.append(zcyl(x, 124.0, Z1 - T - 1, Z1 + 1, 3.2))
            cuts.append(tb.createCylinderOrCone(M(x, 124.0, Z1 + 0.01), 3.15 / 10.0, M(x, 124.0, Z1 - 1.5), 1.6 / 10.0))   # หัวจม 90°
        for c in cuts:
            tb.booleanOperation(sh, c, DIF)
        front = tb.copy(sh)
        tb.booleanOperation(front, box(X0 - 1, Y0 - 1, DECK_Z - 1, X1 + 1, SPLIT_Y, Z1 + 1), INT)
        for tab in tabs:
            tb.booleanOperation(front, tab, UNI)
        rear = tb.copy(sh)
        tb.booleanOperation(rear, box(X0 - 1, SPLIT_Y, Z0 - 1, X1 + 1, Y1 + 1, Z1 + 1), INT)
        of = add_part('Cover_Front v1', [('Cover_Front', front)])
        orr = add_part('Cover_Rear v1', [('Cover_Rear', rear)])

        # 2) หลุมแม่เหล็กในชั้นบน
        fc, fb = find_body('Deck_Front')
        if fc.sketches.itemByName('cover magnet pockets') is None:
          circles(fc, fb, 'cover magnet pockets', FO.CutFeatureOperation, DECK_Z + DECK_T - MAG_H, MAG_H + 0.5, MAGS_F, MAG_D)
        if rc.sketches.itemByName('cover magnet pockets') is None:
          circles(rc, rb, 'cover magnet pockets', FO.CutFeatureOperation, DECK_Z + DECK_T - MAG_H, MAG_H + 0.5, MAGS_R, MAG_D)

        # 3) ชิ้นจำลอง (ของซื้อ): Brio นำทาง, พัดลม 40x40x10, แม่เหล็ก 16 ก้อน
        parts = [('Brio nav 102x27x26.5', box(74.0, Y0 + T, 77.0, 176.0, Y0 + T + 26.5, 104.0)),
                 ('Fan 40x40x10', box(42.0, Y1 - T - 10.0, 55.0, 82.0, Y1 - T, 95.0))]
        for i, (x, y) in enumerate(MAGS_F + MAGS_R):
            parts.append(('magnet cover %d' % i, zcyl(x, y, Z0, Z0 + 3.0, 8.0)))
            parts.append(('magnet deck %d' % i, zcyl(x, y, Z0 - 3.0, Z0, 8.0)))
        add_part('Cover parts (dummy)', parts)
        try:
            design.activateRootComponent()
        except Exception:
            pass
        msg.append('ฝาหน้า %.2f cm3, ฝาหลัง %.2f cm3' % (of.component.bRepBodies.item(0).volume, orr.component.bRepBodies.item(0).volume))
        if not globals().get('BRIDGE'):
            ui.messageBox('เพิ่มฝาบน v1 แล้ว\n' + '\n'.join(msg))
    except Exception:
        if ui:
            ui.messageBox('ผิดพลาด:\n{}'.format(traceback.format_exc()))
