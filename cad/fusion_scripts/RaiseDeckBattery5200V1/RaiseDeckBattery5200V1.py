# autoDrommate — ยกชั้นบน +5 mm + ช่องแบต 3S 5200 (140 x 44 x 30) + ฝาแบตท้ายกว้างขึ้น (17_BATTERY_5200_RAISE, 2026-11-25)
# รันครั้งเดียว (มี attribute กันรันซ้ำ) · ถ้าพังกลางทาง ย้อน timeline กลับจุดเริ่มแล้วโยน error (ไม่ save)
# พิกัดหุ่น: x 0–250 ซ้าย→ขวา, y = ระยะจากหน้า, z จากใต้พื้น A (ดิน = −10) · ทุก occurrence (ยกเว้นล้อ/มอเตอร์/Pi/แบต) มี t = 0
#
# 1) พื้น B: แท่นแบตกว้างขึ้น x 49–217 (เดิม 69–181) z 5–15, ตัดผนังข้างเดิม (x 66–69 / 181–184 ช่วง z 15–30) ออก,
#    ผนังนำใหม่ ซ้าย x 49–52 (y 200.5–239, z 5–25) / ขวา x 198–201 (y 200.5–233, z 15–25) → แบต x 55–195 เหลือข้างละ 3,
#    ผนังหน้าเดิม (y 186–189, x 66–184, ถึง z 30) เป็นตัวหยุดเหมือนเดิม, ช่องสายรัดใหม่ x 44–47 / 203–206 (y 205–225),
#    อุดช่องสายรัดเดิม (ใต้แท่นใหม่), หลุมน็อตตัวเมีย Ø7 z 5–15 ที่น็อตรอยต่อ 8 ตัว (เดิมแท่น/ผนังทับที่วางน็อต)
# 2) เสาท้าย 2 ต้น (45,235) (205,235) ขวางทางสาย XT60 + ฝากว้าง → ย้ายไป (40,182) (210,182): เจาะพื้น A/B (หัวจมใต้พื้น)
#    + ชั้นบน (หัวจมบน) อุดรูเดิมในพื้น B (รูเดิมในชั้นบนอยู่ใต้ฝา ไม่อุด)
# 3) ยืดชิ้นที่คร่อมระดับชั้น +5 (ตัดที่ Zc แล้วสอดแถบหน้าตัดเดิมสูง 5): เสา 6 ต้น (Zc 45), ซุ้มล้อใน L/R (45),
#    กระโปรง FL/RL/RR (22), FR (26.5 เหนือโป่ง N20), กระจังหน้า 2 จุด x 2.5 (27, 36.5) ให้ร่องยังห่างเท่ากัน
# 4) กระโปรงท้าย: ตัดบ่าเดิมออก (RL x 41–69, RR x 181–225) ทำบ่าใหม่ x 39–49 / 217–225 + รูแม่เหล็ก x 45 / 221
# 5) ฝาแบตใหม่ x 41.2–224.8 z 15.2–54 (+ปีก y 245.2–246 z 50–54 ใต้ฝาบน), หลุมจับ 24 x 10 ลึก 2.2 (ไม่ทะลุ ไม่เห็นข้างใน)
# 6) ของจำลอง: ToF 3 ตัว +5, ลบ ToF ขวา y235 (ชนบ่าใหม่; แผนใหม่ไม่ใช้ ToF), แม่เหล็กใหม่ 4, แบต 5200, หัว XT60
# 7) เลื่อนทุก body ของ component ที่อยู่เหนือ z 44.9 ขึ้น 5 (Move feature ใน component)
# 8) เปลี่ยนชื่อ Standoffs_M3x40 x6 → Standoffs_M3x45 x6, ลบ Battery_Door v1 และ LiPo_3S_2200
import traceback
import adsk.core
import adsk.fusion

TAG = 'raise_deck_battery5200_v1'
DZ = 5.0
OLD_POSTS = [(45.0, 235.0), (205.0, 235.0)]
NEW_POSTS = [(40.0, 182.0), (210.0, 182.0)]
BOLT_D, CSK_D, CSK_H = 3.2, 6.3, 1.55
LAP_BOLTS = [(x, y) for x in (50.0, 95.0, 155.0, 200.0) for y in (184.0, 196.0)]
NUT_D = 7.0                          # nyloc M3 มุม 6.35 + เผื่อ
BAT = (55.0, 189.0, 15.0, 195.0, 233.0, 45.0)      # 140 x 44 x 30 [สเปก ผู้ขาย]
MAG_D, MAG_Z = 6.2, 30.0
ABOVE_Z = 44.9
STRETCH = {                          # body: [(Zc, dz), ...] (Zc = ระดับก่อนยืด, จากล่างขึ้นบน)
    'Skirt_FL': [(22.0, DZ)], 'Skirt_RL': [(22.0, DZ)], 'Skirt_RR': [(22.0, DZ)], 'Skirt_FR': [(26.5, DZ)],
    'Wheel_Liner_L': [(45.0, DZ)], 'Wheel_Liner_R': [(45.0, DZ)],
    'Front_Grille': [(27.0, 2.5), (36.5, 2.5)],
}
E = 0.05
BIG = 2000.0


def run(context):
    ui = None
    app = adsk.core.Application.get()
    ui = app.userInterface
    design = adsk.fusion.Design.cast(app.activeProduct)
    root = design.rootComponent
    tl = design.timeline
    start = tl.markerPosition
    created = []
    msg = []
    try:
        if design.attributes.itemByName('autoDrommate', TAG):
            globals()['LAST_MSG'] = 'ทำไปแล้ว (ข้าม)'
            return
        tbm = adsk.fusion.TemporaryBRepManager.get()
        FO = adsk.fusion.FeatureOperations
        UNI = adsk.fusion.BooleanTypes.UnionBooleanType
        DIF = adsk.fusion.BooleanTypes.DifferenceBooleanType
        INT = adsk.fusion.BooleanTypes.IntersectionBooleanType
        VR = adsk.core.ValueInput.createByReal
        M = lambda x, y, z: adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)

        def box(x0, y0, z0, x1, y1, z1):
            obb = adsk.core.OrientedBoundingBox3D.create(
                M((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), adsk.core.Vector3D.create(1, 0, 0), adsk.core.Vector3D.create(0, 1, 0),
                abs(x1 - x0) / 10.0, abs(y1 - y0) / 10.0, abs(z1 - z0) / 10.0)
            return tbm.createBox(obb)

        def cyl(p0, p1, d0, d1=None):
            return tbm.createCylinderOrCone(M(*p0), d0 / 20.0, M(*p1), (d1 if d1 is not None else d0) / 20.0)

        def U(a, *bs):
            for b in bs:
                if not tbm.booleanOperation(a, b, UNI):
                    raise RuntimeError('union ไม่สำเร็จ')
            return a

        def D(a, *bs):
            for b in bs:
                tbm.booleanOperation(a, b, DIF)
            return a

        def vol(b):
            try:
                return b.volume * 1000.0
            except Exception:
                return 0.0

        def move(b, dx, dy, dz):
            m = adsk.core.Matrix3D.create()
            m.translation = adsk.core.Vector3D.create(dx / 10.0, -dy / 10.0, dz / 10.0)
            tbm.transform(b, m)
            return b

        def find(name):
            for occ in root.allOccurrences:
                b = occ.component.bRepBodies.itemByName(name)
                if b:
                    return occ, occ.component, b
            raise RuntimeError('ไม่พบ body ' + name)

        def find_occ(prefix):
            for occ in root.occurrences:
                if occ.component.name.startswith(prefix):
                    return occ
            return None

        def stretch(src, zc, dz):
            lo = tbm.copy(src)
            tbm.booleanOperation(lo, box(-BIG, -BIG, -BIG, BIG, BIG, zc), INT)
            band = tbm.copy(src)
            tbm.booleanOperation(band, box(-BIG, -BIG, zc - dz - E, BIG, BIG, zc), INT)
            up = tbm.copy(src)
            tbm.booleanOperation(up, box(-BIG, -BIG, zc - E, BIG, BIG, BIG), INT)
            out = lo
            for p in (band, up):
                if vol(p) > 1e-6:
                    U(out, move(p, 0, 0, dz))
            return out

        def replace(c, old, tmp):
            nm, ap, mat = old.name, None, None
            try:
                ap = old.appearance
            except Exception:
                pass
            try:
                mat = old.material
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

        def combine(c, target_name, solids, op, label):
            bf = c.features.baseFeatures.add()
            bf.startEdit()
            try:
                for i, s in enumerate(solids):
                    c.bRepBodies.add(s, bf).name = '%s tool %d' % (label, i)
            finally:
                bf.finishEdit()
            col = adsk.core.ObjectCollection.create()
            for i in range(bf.bodies.count):
                col.add(bf.bodies.item(i))
            tgt = c.bRepBodies.itemByName(target_name)
            v0 = vol(tgt)
            ci = c.features.combineFeatures.createInput(tgt, col)
            ci.operation = op
            ci.isKeepToolBodies = False
            c.features.combineFeatures.add(ci)
            tgt = c.bRepBodies.itemByName(target_name)
            msg.append('  %s: %s %+.0f mm3' % (target_name, label, vol(tgt) - v0))

        def new_part(name, solids_named, appearance_name):
            occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
            created.append(occ)
            c = occ.component
            c.name = name
            bf = c.features.baseFeatures.add()
            bf.startEdit()
            try:
                for (n, s) in solids_named:
                    c.bRepBodies.add(s, bf).name = n
            finally:
                bf.finishEdit()
            ap = design.appearances.itemByName(appearance_name)
            for i in range(c.bRepBodies.count):
                if ap:
                    c.bRepBodies.item(i).appearance = ap
            try:
                occ.isGrounded = True
            except Exception:
                pass
            return occ

        # ---------- 0) จัดกลุ่มชิ้นเหนือชั้น (ก่อนแก้อะไร)
        above = []
        for occ in root.occurrences:
            if occ.childOccurrences.count or occ.bRepBodies.count == 0:
                continue
            bb = occ.boundingBox
            if bb.minPoint.z * 10.0 >= ABOVE_Z:
                above.append(occ)
        msg.append('ชิ้นเหนือชั้น %d: %s' % (len(above), ', '.join(o.component.name for o in above)))
        if len(above) < 20:
            raise RuntimeError('จำนวนชิ้นเหนือชั้นน้อยผิดปกติ %d' % len(above))

        # ---------- 1) พื้น B: แท่น + ผนัง + อุดรู
        _, cB, _ = find('Floor_B')
        _, cA, _ = find('Floor_A')
        joins = [box(49.0, 189.0, 4.99, 69.2, 250.0, 15.0), box(180.8, 189.0, 4.99, 217.0, 250.0, 15.0),
                 box(49.0, 200.5, 4.99, 52.0, 239.0, 25.0), box(198.0, 200.5, 14.99, 201.0, 233.0, 25.0),
                 box(59.9, 201.9, -0.01, 63.1, 222.1, 5.01), box(186.9, 201.9, -0.01, 190.1, 222.1, 5.01)]
        for (x, y) in OLD_POSTS:
            joins.append(cyl((x, y, -0.01), (x, y, 5.01), 7.0))
        combine(cB, 'Floor_B', joins, FO.JoinFeatureOperation, 'แท่นแบตกว้าง+ผนังนำ+อุดรูเดิม')
        cuts = [box(65.8, 189.0, 15.0, 69.2, 229.2, 30.5), box(180.8, 189.0, 15.0, 184.2, 229.2, 30.5),
                box(44.0, 205.0, -1.0, 47.0, 225.0, 15.5), box(203.0, 205.0, -1.0, 206.0, 225.0, 15.5)]
        for (x, y) in LAP_BOLTS:
            cuts.append(cyl((x, y, 5.0), (x, y, 15.1), NUT_D))
        for (x, y) in NEW_POSTS:
            cuts.append(cyl((x, y, -1.0), (x, y, 6.0), BOLT_D))
        combine(cB, 'Floor_B', cuts, FO.CutFeatureOperation, 'ตัดผนังเดิม+ช่องสายรัด+หลุมน็อต+รูเสาใหม่')
        cutsA = []
        for (x, y) in NEW_POSTS:
            cutsA.append(cyl((x, y, -1.0), (x, y, 6.0), BOLT_D))
            cutsA.append(cyl((x, y, -0.01), (x, y, CSK_H), CSK_D + 0.02, BOLT_D))
        combine(cA, 'Floor_A', cutsA, FO.CutFeatureOperation, 'รูเสาใหม่+หัวจม')

        # ---------- 2) ชั้นบน (ก่อนเลื่อน: ผิวบน z 49)
        _, cR, _ = find('Deck_Rear')
        cutsD = []
        for (x, y) in NEW_POSTS:
            cutsD.append(cyl((x, y, 44.0), (x, y, 56.0), BOLT_D))
            cutsD.append(cyl((x, y, 49.0 - CSK_H), (x, y, 49.01), BOLT_D, CSK_D + 0.02))
        combine(cR, 'Deck_Rear', cutsD, FO.CutFeatureOperation, 'รูเสาใหม่+หัวจม')

        # ---------- 3) เสา: ยืด 40 → 45 + ย้าย 2 ต้นท้าย
        so = find_occ('Standoffs_M3x40')
        if so is None:
            raise RuntimeError('ไม่พบ Standoffs_M3x40 x6')
        cS = so.component
        olds = [cS.bRepBodies.item(i) for i in range(cS.bRepBodies.count)]
        for b in olds:
            bb = b.boundingBox
            cx, cy = (bb.minPoint.x + bb.maxPoint.x) * 5.0, -(bb.minPoint.y + bb.maxPoint.y) * 5.0
            t = stretch(tbm.copy(b), 45.0, DZ)
            for (o, n) in zip(OLD_POSTS, NEW_POSTS):
                if abs(cx - o[0]) < 1 and abs(cy - o[1]) < 1:
                    move(t, n[0] - o[0], n[1] - o[1], 0)
            replace(cS, b, t)
        cS.name = 'Standoffs_M3x45 x6'
        msg.append('เสา 6 ต้น → 45 mm, ย้าย (45,235)→(40,182), (205,235)→(210,182)')

        # ---------- 4) ยืดชิ้นคร่อม + กระโปรงท้าย
        for (bn, steps) in STRETCH.items():
            _, c, b = find(bn)
            v0 = vol(b)
            t = tbm.copy(b)
            for (zc, dz) in steps:
                t = stretch(t, zc, dz)
            if bn == 'Skirt_RL':
                D(t, box(41.0, 242.3, 4.9, 69.2, 250.1, 55.5))
                U(t, box(39.0, 242.4, 5.0, 49.0, 246.0, 50.0), box(39.0, 242.4, 5.0, 41.05, 247.7, 50.0))
                D(t, cyl((45.0, 242.9, MAG_Z), (45.0, 246.1, MAG_Z), MAG_D))
            if bn == 'Skirt_RR':
                D(t, box(180.8, 242.3, 4.9, 225.0, 250.1, 55.5))
                U(t, box(217.0, 242.4, 5.0, 225.05, 246.0, 50.0))
                D(t, cyl((221.0, 242.9, MAG_Z), (221.0, 246.1, MAG_Z), MAG_D))
            nb = replace(c, b, t)
            msg.append('  ยืด %s: %.0f → %.0f mm3' % (bn, v0, vol(nb)))

        # ---------- 5) ฝาแบตใหม่
        door = U(box(41.2, 246.0, 15.2, 224.8, 250.0, 54.0), box(41.2, 245.2, 50.0, 224.8, 246.01, 54.0))
        D(door, box(121.0, 247.8, 24.0, 145.0, 250.1, 34.0))
        for x in (45.0, 221.0):
            D(door, cyl((x, 245.9, MAG_Z), (x, 249.1, MAG_Z), MAG_D))
        new_part('Battery_Door v2', [('Battery_Door', door)], 'AD printed PETG')

        # ---------- 6) ของจำลอง
        sp = find_occ('Skirt parts (dummy)')
        if sp is not None:
            c = sp.component
            rm, mv = [], adsk.core.ObjectCollection.create()
            for i in range(c.bRepBodies.count):
                b = c.bRepBodies.item(i)
                if b.name.startswith('magnet') or b.name == 'ToF VL53L1X right y235':
                    rm.append(b)
                elif b.name.startswith('ToF'):
                    mv.add(b)
            for b in rm:
                c.features.removeFeatures.add(b)
            if mv.count:
                mi = c.features.moveFeatures.createInput2(mv)
                mi.defineAsTranslateXYZ(VR(0), VR(0), VR(DZ / 10.0), True)
                c.features.moveFeatures.add(mi)
            mags = []
            for x in (45.0, 221.0):
                mags.append(cyl((x, 246.0, MAG_Z), (x, 249.0, MAG_Z), 6.0))
                mags.append(cyl((x, 243.0, MAG_Z), (x, 246.0, MAG_Z), 6.0))
            bf = c.features.baseFeatures.add()
            bf.startEdit()
            try:
                for (n, s) in zip(('magnet door x45', 'magnet skirt x45', 'magnet door x221', 'magnet skirt x221'), mags):
                    c.bRepBodies.add(s, bf).name = n
            finally:
                bf.finishEdit()
            msg.append('Skirt parts: ลบ %d (แม่เหล็กเดิม + ToF y235), ToF +5 %d ตัว, แม่เหล็กใหม่ 4' % (len(rm), mv.count))
        new_part('LiPo_3S_5200 (140x44x30)', [('LiPo 3S 5200 140x44x30', box(*BAT))], 'AD stand-in (not a made part)')
        new_part('XT60 junction (dummy)', [('XT60 pair + 12AWG loop [assumed]', box(150.0, 234.0, 22.0, 200.0, 244.0, 38.0))],
                 'AD stand-in (not a made part)')

        # ---------- 7) เลื่อนชิ้นเหนือชั้น +5
        done = set()
        for occ in above:
            c = occ.component
            if c.entityToken in done:
                continue
            done.add(c.entityToken)
            col = adsk.core.ObjectCollection.create()
            for i in range(c.bRepBodies.count):
                col.add(c.bRepBodies.item(i))
            mi = c.features.moveFeatures.createInput2(col)
            mi.defineAsTranslateXYZ(VR(0), VR(0), VR(DZ / 10.0), True)
            c.features.moveFeatures.add(mi)
        msg.append('เลื่อน +5: %d component' % len(done))

        # ---------- 8) ลบของเดิม (ทำท้ายสุด เพราะย้อน timeline ไม่ได้)
        for pre in ('Battery_Door v1', 'LiPo_3S_2200'):
            o = find_occ(pre)
            if o is not None:
                o.deleteMe()
                msg.append('ลบ ' + pre)
        design.attributes.add('autoDrommate', TAG, '1')
        globals()['LAST_MSG'] = '\n'.join(msg)
        if not globals().get('BRIDGE'):
            ui.messageBox('\n'.join(msg))
    except Exception:
        err = traceback.format_exc()
        try:
            for o in created:
                try:
                    o.deleteMe()
                except Exception:
                    pass
            tl.markerPosition = start
            tl.deleteAllAfterMarker()
            err += '\n[ย้อน timeline กลับ %d แล้ว]' % start
        except Exception:
            err += '\n[ย้อน timeline ไม่สำเร็จ]\n' + traceback.format_exc()
        globals()['LAST_MSG'] = '\n'.join(msg) + '\n' + err
        if globals().get('BRIDGE'):
            raise RuntimeError('\n'.join(msg) + '\n' + err)
        if ui:
            ui.messageBox('ผิดพลาด:\n' + err)
