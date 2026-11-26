# งาน 156 (2026-11-26): ฝาบนยึดชั้นบนด้วยน็อต M3 แทนแม่เหล็ก (Joo: "เปลี่ยนจากแม่เหล็กเป็นน็อต M3 ... จะได้ไม่ต้องหาซื้อแม่เหล็ก", "ข้อหนึ่งโอเค")
# ต่างจากที่เสนอ (น็อตจากบนหลังคาที่หัวเสา 6 ต้น): งาน 154/155 พบว่าหลังคาฝาโค้ง R ~22.7 ที่ขอบ และมุมฝาโค้งในแนวราบ R ~15
#   → หัวเสาขอบอยู่ใต้ผิวโค้ง (หลังคาที่ x 35 สูง 110.5, ที่ x 31 สูง 106.5) ใส่น็อตหัวจมแนวดิ่งไม่ได้
#   → ยึดฝาที่ผนังตรงด้วย M3x10 หัวจมแนวนอน เข้าก้อนรับ (พิมพ์ติดชั้นบน) มีช่องหย่อนน็อตจากด้านบน: ฝาหน้า 2 จุด ฝาหลัง 3 จุด
#   ฝาหน้า-ฝาหลังยังต่อกันด้วยแผ่นลิ้น + M3 เดิม (60,124) (190,124)
# 1) เสาขอบ 6 ต้นในฝา (ติดผนัง) คงไว้เป็นเสารับ อุดหลุมแม่เหล็กที่โคน; อุดหลุมแม่เหล็กในชั้นบนทั้ง 8 จุด
# 2) เสากลาง 2 ต้น (70,114) (175,114) ชิ้นแยก: ยึดลงชั้นบนด้วย M3x10 หัวจมจากใต้ชั้นบน + น็อตในช่องหกเหลี่ยมที่โคนเสา
#    หัวเสาสวมเบ้าใต้หลังคา (เบ้าเดิมจากงาน 151) เป็นตัวนำตอนวางฝา; อุดรูน็อตแนวนอนเดิมของงาน 151
# 3) ลบชิ้นจำลองแม่เหล็ก 16 ก้อน และน็อต M3x25 ของงาน 151; ใส่ชิ้นจำลองน็อต/น็อตตัวเมียใหม่
# ตรวจชน > 1 mm3 = ย้อนกลับ ไม่ save
import math, traceback
TAG = 'cover_m3_no_magnets_v1'
MAGS = [(31.0, 17.0), (219.0, 17.0), (70.0, 114.0), (175.0, 114.0), (31.0, 212.0), (219.0, 165.0), (219.0, 240.0), (31.0, 240.0)]
MID = [(70.0, 114.0), (175.0, 114.0)]
MAG_D, MAG_H, DECK_Z0, DECK_Z1 = 8.2, 3.1, 50.0, 54.0
ZB, ZR, BZ_OLD = 54.0, 112.6, 105.6
SOCK_OD, SOCK_ID, SOCK_H, SPLIT_Y = 18.0, 12.4, 12.0, 120.0
NUT_AF, NUT_H, HD = 5.8, 2.6, 3.2
BLK_Z0, BLK_Z1, BZ = 54.0, 64.0, 59.0        # ก้อนรับน็อตข้างผนัง สูง 10, แกนน็อต z 59
BLK_W, BLK_D, GAP = 12.0, 8.6, 0.3
# (ชิ้นชั้นบน, ชิ้นฝา, ผนัง, ตำแหน่งตามแนวผนัง)  ผนัง L: ผิวนอก x 26 / R: x 224 / B: y 245; ผิวใน = นอก ∓ 2.4
JOINTS = [('Deck_Front', 'Cover_Front', 'L', 36.0), ('Deck_Front', 'Cover_Front', 'R', 36.0),
          ('Deck_Rear', 'Cover_Rear', 'R', 185.0), ('Deck_Rear', 'Cover_Rear', 'B', 88.0), ('Deck_Rear', 'Cover_Rear', 'B', 190.0)]
WALL_OUT = {'L': 26.0, 'R': 224.0, 'B': 245.0}
WT = 2.4
design = adsk.fusion.Design.cast(app.activeProduct)
if design is None:
    raise RuntimeError('ยังไม่ได้เปิดแบบหุ่น')
root = design.rootComponent
tl = design.timeline
tbm = adsk.fusion.TemporaryBRepManager.get()
UNI = adsk.fusion.BooleanTypes.UnionBooleanType
DIF = adsk.fusion.BooleanTypes.DifferenceBooleanType
INT = adsk.fusion.BooleanTypes.IntersectionBooleanType
M = lambda x, y, z: adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)

def box(x0, y0, z0, x1, y1, z1):
    return tbm.createBox(adsk.core.OrientedBoundingBox3D.create(
        M((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), adsk.core.Vector3D.create(1, 0, 0), adsk.core.Vector3D.create(0, 1, 0),
        abs(x1 - x0) / 10.0, abs(y1 - y0) / 10.0, abs(z1 - z0) / 10.0))
def cyl(p0, p1, d):
    return tbm.createCylinderOrCone(M(*p0), d / 20.0, M(*p1), d / 20.0)
def cone(p0, d0, p1, d1):
    return tbm.createCylinderOrCone(M(*p0), d0 / 20.0, M(*p1), d1 / 20.0)
def hexz(x, y, z0, z1, af):
    s = af / math.sqrt(3.0)
    h = None
    for a in (0.0, 60.0, 120.0):
        r = math.radians(a)
        b = tbm.createBox(adsk.core.OrientedBoundingBox3D.create(M(x, y, (z0 + z1) / 2), adsk.core.Vector3D.create(math.cos(r), -math.sin(r), 0),
                          adsk.core.Vector3D.create(math.sin(r), math.cos(r), 0), s / 10.0, af / 10.0, (z1 - z0) / 10.0))
        if h is None:
            h = b
        else:
            tbm.booleanOperation(h, b, UNI)
    return h
def U(a, *bs):
    for b in bs:
        if not tbm.booleanOperation(a, b, UNI):
            raise RuntimeError('union ไม่สำเร็จ')
    return a
def D(a, *bs):
    for b in bs:
        tbm.booleanOperation(a, b, DIF)
    return a
def X(a, b):
    tbm.booleanOperation(a, b, INT)
    return a
def mm_bb(bb):
    return 'x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (bb.minPoint.x * 10, bb.maxPoint.x * 10, -bb.maxPoint.y * 10, -bb.minPoint.y * 10, bb.minPoint.z * 10, bb.maxPoint.z * 10)
def find(name):
    for occ in root.allOccurrences:
        b = occ.component.bRepBodies.itemByName(name)
        if b:
            if not occ.transform2.isEqualTo(adsk.core.Matrix3D.create()):
                raise RuntimeError(name + ' transform ไม่ใช่ identity')
            return occ, occ.component, b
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
def add_bodies(comp, items, ap=None):
    bf = comp.features.baseFeatures.add()
    bf.startEdit()
    try:
        for nm, t in items:
            comp.bRepBodies.add(t, bf).name = nm
    finally:
        bf.finishEdit()
    out = [bf.bodies.item(i) for i in range(bf.bodies.count)]
    for b in out:
        if ap is not None:
            try:
                b.appearance = ap
            except Exception:
                pass
    return out

def joint_geom(wall, s):
    """ก้อนรับ, รูในก้อน, ช่องน็อต, รู+หัวจมในผนัง, ชิ้นจำลองน็อต/น็อตตัวเมีย"""
    o = WALL_OUT[wall]
    if wall in ('L', 'R'):
        sg = 1.0 if wall == 'L' else -1.0           # ทิศเข้าใน
        i0 = o + sg * (WT + GAP)
        i1 = i0 + sg * BLK_D
        blk = box(min(i0, i1), s - BLK_W / 2, BLK_Z0 - 0.1, max(i0, i1), s + BLK_W / 2, BLK_Z1)
        tip = o + sg * 10.0
        hole_b = cyl((i0 - sg * 0.5, s, BZ), (tip + sg * 0.5, s, BZ), HD)
        n0 = o + sg * 4.7
        n1 = o + sg * 7.3
        slot = box(min(n0, n1), s - NUT_AF / 2, BZ - NUT_AF / 2 - 0.3, max(n0, n1), s + NUT_AF / 2, BLK_Z1 + 0.5)
        hole_w = cyl((o - sg * 1.0, s, BZ), (o + sg * (WT + GAP + 0.2), s, BZ), HD)
        csk = cone((o - sg * 0.01, s, BZ), 6.4, (o + sg * 1.6, s, BZ), 3.0)
        bolt = cyl((o + sg * 1.6, s, BZ), (tip, s, BZ), 3.0)
        nut = cyl((o + sg * 4.8, s, BZ), (o + sg * 7.2, s, BZ), 5.5)
    else:
        sg = -1.0
        i0 = o + sg * (WT + GAP)
        i1 = i0 + sg * BLK_D
        blk = box(s - BLK_W / 2, min(i0, i1), BLK_Z0 - 0.1, s + BLK_W / 2, max(i0, i1), BLK_Z1)
        tip = o + sg * 10.0
        hole_b = cyl((s, i0 - sg * 0.5, BZ), (s, tip + sg * 0.5, BZ), HD)
        n0 = o + sg * 4.7
        n1 = o + sg * 7.3
        slot = box(s - NUT_AF / 2, min(n0, n1), BZ - NUT_AF / 2 - 0.3, s + NUT_AF / 2, max(n0, n1), BLK_Z1 + 0.5)
        hole_w = cyl((s, o - sg * 1.0, BZ), (s, o + sg * (WT + GAP + 0.2), BZ), HD)
        csk = cone((s, o - sg * 0.01, BZ), 6.4, (s, o + sg * 1.6, BZ), 3.0)
        bolt = cyl((s, o + sg * 1.6, BZ), (s, tip, BZ), 3.0)
        nut = cyl((s, o + sg * 4.8, BZ), (s, o + sg * 7.2, BZ), 5.5)
    return blk, hole_b, slot, hole_w, csk, bolt, nut

if design.attributes.itemByName('autoDrommate', TAG):
    print('ทำไปแล้ว (ข้าม)')
else:
    start = tl.markerPosition
    try:
        edits = {}
        def tmp_of(bn):
            if bn not in edits:
                occ, c, b = find(bn)
                edits[bn] = (c, b, tbm.copy(b))
            return edits[bn][2]
        newsolids, dums = [], []
        # 1) อุดหลุมแม่เหล็กชั้นบน 8 จุด
        for (x, y) in MAGS:
            dn = 'Deck_Front' if y < 120 else 'Deck_Rear'
            t = tmp_of(dn)
            plug = cyl((x, y, DECK_Z1 - MAG_H - 0.05), (x, y, DECK_Z1), MAG_D + 0.2)
            U(t, plug)
        # อุดหลุมแม่เหล็กที่โคนเสาขอบ 6 ต้นในฝา
        for (x, y) in MAGS:
            if (x, y) in MID:
                continue
            cn = 'Cover_Front' if y < 120 else 'Cover_Rear'
            t = tmp_of(cn)
            U(t, cyl((x, y, ZB), (x, y, ZB + MAG_H + 0.1), MAG_D + 0.2))
        # 2) เสากลาง: รู M3 + หัวจมใต้ชั้นบน; อุดรูแนวนอนเดิมในเบ้า
        for (x, y) in MID:
            t = tmp_of('Deck_Front')
            D(t, cyl((x, y, DECK_Z0 - 1.0), (x, y, DECK_Z1 + 1.0), HD))
            D(t, cone((x, y, DECK_Z0 - 0.01), 6.4, (x, y, DECK_Z0 + 1.6), 3.0))
            dums.append(('M3x10 countersunk bolt [ISO 10642] under deck @(%.0f,%.0f)' % (x, y), cyl((x, y, DECK_Z0 + 1.6), (x, y, DECK_Z0 + 10.0), 3.0)))
            dums.append(('M3 hex nut [ISO 4032, round approx] post foot @(%.0f,%.0f)' % (x, y), cyl((x, y, ZB + 0.1), (x, y, ZB + 2.5), 5.5)))
            t = tmp_of('Cover_Front')
            ring = cyl((x, y, ZR - SOCK_H), (x, y, ZR), SOCK_OD)
            D(ring, cyl((x, y, ZR - SOCK_H - 1), (x, y, ZR + 1), SOCK_ID))
            X(ring, box(x - 20, y - 20, ZR - SOCK_H - 1, x + 20, SPLIT_Y, ZR + 1))
            U(t, X(cyl((x - SOCK_OD, y, BZ_OLD), (x + SOCK_OD, y, BZ_OLD), HD + 0.2), ring))
        # 3) ก้อนรับน็อตข้างผนัง
        for (dn, cn, wall, s) in JOINTS:
            blk, hole_b, slot, hole_w, csk, bolt, nut = joint_geom(wall, s)
            newsolids.append(('block %s %s%.0f' % (dn, wall, s), tbm.copy(blk), cn))
            t = tmp_of(dn)
            U(t, blk)
            D(t, hole_b, slot)
            t = tmp_of(cn)
            D(t, hole_w, csk)
            dums.append(('M3x10 countersunk bolt [ISO 10642] cover wall %s%.0f' % (wall, s), bolt))
            dums.append(('M3 hex nut [ISO 4032, round approx] in deck block %s%.0f' % (wall, s), nut))
        for bn, (c, b, t) in edits.items():
            v0 = b.volume * 1000
            nb = replace(c, b, t)
            print('%s: %.0f → %.0f mm3' % (bn, v0, nb.volume * 1000))
        # เสากลางใหม่
        pc = None
        for occ in root.allOccurrences:
            if occ.component.name.startswith('Cover_Posts'):
                pc = occ.component
        if pc is None:
            raise RuntimeError('ไม่พบ Cover_Posts')
        pap, pmat = None, None
        for i in range(pc.bRepBodies.count - 1, -1, -1):
            b = pc.bRepBodies.item(i)
            pap, pmat = b.appearance, b.material
            pc.features.removeFeatures.add(b)
        posts = []
        for (x, y) in MID:
            p = cyl((x, y, ZB), (x, y, ZR), 12.0)
            D(p, hexz(x, y, ZB - 1.0, ZB + NUT_H, NUT_AF), cyl((x, y, ZB - 1.0), (x, y, ZB + 12.0), HD))
            posts.append(('Cover_Post_%s (%.0f,%.0f) D12x58.6 support post, M3 from under deck' % ('L' if x < 125 else 'R', x, y), p))
        pb = add_bodies(pc, posts, pap)
        for b in pb:
            try:
                b.material = pmat
            except Exception:
                pass
            print('  %s %s' % (b.name, mm_bb(b.boundingBox)))
        # ชิ้นจำลอง: ลบแม่เหล็ก + น็อตงาน 151
        for occ in list(root.allOccurrences):
            if occ.component.name.startswith('Cover post fasteners (dummy)'):
                occ.deleteMe()
                print('ลบชิ้นจำลองน็อตงาน 151')
                break
        nmag = 0
        for occ in root.allOccurrences:
            if occ.component.name.startswith('Cover parts (dummy)'):
                c = occ.component
                for i in range(c.bRepBodies.count - 1, -1, -1):
                    b = c.bRepBodies.item(i)
                    if b.name.startswith(('magnet cover', 'magnet deck')):
                        c.features.removeFeatures.add(b)
                        nmag += 1
        print('ลบชิ้นจำลองแม่เหล็ก %d ก้อน' % nmag)
        docc = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        docc.component.name = 'Cover M3 fasteners (dummy)'
        add_bodies(docc.component, dums, design.appearances.itemByName('AD stand-in (not a made part)'))
        try:
            docc.isGrounded = True
        except Exception:
            pass
        # ตรวจชน
        dn_set = set(n for n, _ in dums)
        others = []
        for occ in root.allOccurrences:
            if occ.component.name.startswith('Wiring'):
                continue
            for j in range(occ.component.bRepBodies.count):
                b = occ.component.bRepBodies.item(j)
                if not b.isSolid or b.name in dn_set:
                    continue
                tt = tbm.copy(b)
                tbm.transform(tt, occ.transform2)
                others.append((occ.component.name + ' / ' + b.name, b.name, tt))
        def hits_of(na, ta, skip=()):
            out = []
            for full, short, tb in others:
                if short in skip or not ta.boundingBox.intersects(tb.boundingBox):
                    continue
                a = tbm.copy(ta)
                tbm.booleanOperation(a, tb, INT)
                v = a.volume * 1000
                if v > 1.0:
                    out.append('%s x %s: %.1f mm3' % (na, full, v))
            return out
        hard = []
        for na, ta in dums:
            hard += hits_of(na, ta)
        for na, ta, cn in newsolids:
            hard += hits_of(na, ta, skip=('Deck_Front', 'Deck_Rear'))
        for b in pb:
            hard += hits_of(b.name, tbm.copy(b), skip=(b.name,))
        print('ชน: %s' % (hard if hard else 'ไม่มี'))
        if hard:
            raise RuntimeError('ชน: ย้อนกลับ ไม่ save')
        design.attributes.add('autoDrommate', TAG, '1')
        app.activeDocument.save('autoDrommate: cover fixed with M3 (5 side bolts into deck blocks, 2 mid posts bolted from under deck), magnets removed (156)')
        print('saved')
    except Exception:
        print(traceback.format_exc())
        try:
            if tl.markerPosition > start:
                tl.markerPosition = start
                tl.deleteAllAfterMarker()
                print('[ย้อน timeline กลับ %d แล้ว ไม่ save]' % start)
        except Exception:
            print('[ย้อนไม่สำเร็จ] ' + traceback.format_exc().splitlines()[-1])
    try:
        vp = app.activeViewport
        cam = vp.camera
        cam.target = M(125, 120, 60)
        cam.eye = M(-60, 300, 160)
        cam.upVector = adsk.core.Vector3D.create(0, 0, 1)
        cam.isSmoothTransition = False
        vp.camera = cam
        vp.refresh()
        vp.saveAsImageFile(RESULT_PREFIX + '_rear_iso.png', 1600, 1000)
    except Exception:
        print('[ภาพไม่ได้] ' + traceback.format_exc().splitlines()[-1])
