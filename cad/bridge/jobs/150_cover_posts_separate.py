# งาน 150 (2026-11-26): เสาแม่เหล็กฝาหน้า 2 ต้นที่ลอยกลางฝา (70,114) (175,114) → แยกเป็นชิ้นพิมพ์ ยึดด้วย M3
#   Joo: "ถ้าเกิดว่าพิมพ์แยกให้เป็นแบบยึดด้วย nut m3 ก็ได้" + "รู้สึกว่าจะดีกว่าด้วย"
#   อีก 6 ต้น (x 31 / 219, y 240) ติดผนังฝาอยู่แล้ว (ผนังใน x 28.4 / 221.6, y 242.6 ทับเสา Ø12) → คงไว้ ไม่แยก
# เสาเดิม (job 148/149 อ่านจาก Fusion): Ø12, z 54.0–112.6 (ใต้หลังคา), หลังคาหนา 2.4 → บนสุด 115.0
# แบบใหม่:
#   ฝา: ตัดเสาออก (Ø12.2 z 53–112.6), เจาะรู Ø3.2 ทะลุหลังคา (M3 clearance)
#   เสา (ชิ้นพิมพ์แยก สีเดียวกับฝา): Ø12 ยาว 58.6, หลุมแม่เหล็ก Ø8.2 ลึก 3.1 ปลายล่าง (เหมือนเดิม),
#       ปลายบน: ช่องน็อต M3 หกเหลี่ยม AF 5.8 ลึก 2.6 [น็อต M3 AF 5.5 หนา 2.4 สเปก ISO 4032 + เผื่อ 0.3/0.2] + รู Ø3.2 ลึก 12
#       พิมพ์ตั้ง ปลายช่องน็อตลงเตียง: ไม่ต้อง support
#   ยึด: น็อต M3x8 หัวอยู่บนหลังคา (หลังคา 2.4 + ช่องน็อต 2.6 + เข้าเนื้อเสา 3) + น็อตตัวเมีย M3 ในช่อง
# ตรวจชน > 1 mm3 = ย้อนกลับ ไม่ save
import math, traceback
TAG = 'cover_posts_separate_v1'
POSTS = [(70.0, 114.0), (175.0, 114.0)]
ZB, ZR, ROOF_T = 54.0, 112.6, 2.4
POST_D, MAG_D, MAG_H = 12.0, 8.2, 3.1
NUT_AF, NUT_H, HOLE_D, HOLE_L = 5.8, 2.6, 3.2, 12.0
design = adsk.fusion.Design.cast(app.activeProduct)
if design is None:
    raise RuntimeError('ยังไม่ได้เปิดแบบหุ่นใน Fusion: ไม่ทำอะไร')
root = design.rootComponent
tl = design.timeline
tbm = adsk.fusion.TemporaryBRepManager.get()
UNI = adsk.fusion.BooleanTypes.UnionBooleanType
DIF = adsk.fusion.BooleanTypes.DifferenceBooleanType
INT = adsk.fusion.BooleanTypes.IntersectionBooleanType
M = lambda x, y, z: adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)

def zcyl(x, y, z0, z1, d):
    return tbm.createCylinderOrCone(M(x, y, z0), d / 20.0, M(x, y, z1), d / 20.0)

def hexz(x, y, z0, z1, af):
    s = af / math.sqrt(3.0)
    h = None
    for a in (0.0, 60.0, 120.0):
        r = math.radians(a)
        L = adsk.core.Vector3D.create(math.cos(r), -math.sin(r), 0)
        W = adsk.core.Vector3D.create(math.sin(r), math.cos(r), 0)
        b = tbm.createBox(adsk.core.OrientedBoundingBox3D.create(M(x, y, (z0 + z1) / 2), L, W, s / 10.0, af / 10.0, (z1 - z0) / 10.0))
        if h is None:
            h = b
        else:
            tbm.booleanOperation(h, b, UNI)
    return h

def mm_bb(bb):
    return 'x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (bb.minPoint.x * 10, bb.maxPoint.x * 10, -bb.maxPoint.y * 10, -bb.minPoint.y * 10, bb.minPoint.z * 10, bb.maxPoint.z * 10)

def add_bodies(comp, items, ap=None):
    bf = comp.features.baseFeatures.add()
    bf.startEdit()
    try:
        for nm, t in items:
            comp.bRepBodies.add(t, bf).name = nm
    finally:
        bf.finishEdit()
    out = [bf.bodies.item(i) for i in range(bf.bodies.count)]
    if ap is not None:
        for b in out:
            try:
                b.appearance = ap
            except Exception:
                pass
    return out

if design.attributes.itemByName('autoDrommate', TAG):
    print('ทำไปแล้ว (ข้าม)')
else:
    start = tl.markerPosition
    try:
        occ = [o for o in root.allOccurrences if o.component.name.startswith('Cover_Front')]
        if len(occ) != 1:
            raise RuntimeError('เจอ Cover_Front %d ตัว' % len(occ))
        fo = occ[0]
        fc = fo.component
        cb = fc.bRepBodies.itemByName('Cover_Front')
        if cb is None:
            raise RuntimeError('ไม่พบ body Cover_Front')
        if not fo.transform2.isEqualTo(adsk.core.Matrix3D.create()):
            raise RuntimeError('Cover_Front ถูกย้ายตำแหน่ง (transform ไม่ใช่ identity): พิกัดไม่ตรง ไม่ทำ')
        top = cb.boundingBox.maxPoint.z * 10
        print('Cover_Front เดิม %s  ปริมาตร %.0f mm3' % (mm_bb(cb.boundingBox), cb.volume * 1000))
        if abs(top - (ZR + ROOF_T)) > 0.05:
            raise RuntimeError('หลังคาบนสุด z %.2f ไม่ใช่ %.1f: ไม่ทำ' % (top, ZR + ROOF_T))
        ap, mat = cb.appearance, cb.material
        t = tbm.copy(cb)
        for (x, y) in POSTS:
            tbm.booleanOperation(t, zcyl(x, y, ZB - 1.0, ZR, POST_D + 0.2), DIF)
            tbm.booleanOperation(t, zcyl(x, y, ZR - 1.0, ZR + ROOF_T + 1.0, HOLE_D), DIF)
        bf = fc.features.baseFeatures.add()
        bf.startEdit()
        try:
            fc.bRepBodies.add(t, bf)
        finally:
            bf.finishEdit()
        nb = bf.bodies.item(bf.bodies.count - 1)
        fc.features.removeFeatures.add(cb)
        nb.name = 'Cover_Front'
        for (attr, v) in (('material', mat), ('appearance', ap)):
            try:
                setattr(nb, attr, v)
            except Exception:
                pass
        print('Cover_Front ใหม่ %.0f mm3 (ตัดเสา 2 ต้น + รู M3 Ø3.2 บนหลังคา)' % (nb.volume * 1000))
        # เสาแยก
        posts = []
        for i, (x, y) in enumerate(POSTS):
            p = zcyl(x, y, ZB, ZR, POST_D)
            tbm.booleanOperation(p, zcyl(x, y, ZB - 1.0, ZB + MAG_H, MAG_D), DIF)
            tbm.booleanOperation(p, hexz(x, y, ZR - NUT_H, ZR + 1.0, NUT_AF), DIF)
            tbm.booleanOperation(p, zcyl(x, y, ZR - HOLE_L, ZR + 1.0, HOLE_D), DIF)
            posts.append(('Cover_Post_%s (%.0f,%.0f) Ø12x58.6 magnet post, M3 nut top' % ('L' if x < 125 else 'R', x, y), p))
        pocc = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        pocc.component.name = 'Cover_Posts (printed, separate) v1'
        pb = add_bodies(pocc.component, posts, ap)
        for b in pb:
            try:
                b.material = mat
            except Exception:
                pass
        # ชิ้นจำลองน็อต (stand-in)
        sap = design.appearances.itemByName('AD stand-in (not a made part)')
        dummies = []
        for (x, y) in POSTS:
            dummies.append(('M3x8 socket head bolt head D5.5x3 [ISO 4762] @(%.0f,%.0f)' % (x, y), zcyl(x, y, ZR + ROOF_T, ZR + ROOF_T + 3.0, 5.5)))
            dummies.append(('M3x8 bolt shank D3 [ISO 4762] @(%.0f,%.0f)' % (x, y), zcyl(x, y, ZR + ROOF_T - 8.0, ZR + ROOF_T, 3.0)))
            dummies.append(('M3 hex nut AF5.5x2.4 [ISO 4032, round approx D5.5] @(%.0f,%.0f)' % (x, y), zcyl(x, y, ZR - 2.4, ZR, 5.5)))
        docc = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        docc.component.name = 'Cover post fasteners (dummy)'
        add_bodies(docc.component, dummies, sap)
        for o in (pocc, docc):
            try:
                o.isGrounded = True
            except Exception:
                pass
        for b in pb:
            print('  %s  %s  %.0f mm3' % (b.name, mm_bb(b.boundingBox), b.volume * 1000))
        # ตรวจชน: เสา + น็อต กับทุกชิ้น
        newp = (pocc.fullPathName, docc.fullPathName)
        mine, others = [], []
        for x in root.allOccurrences:
            if x.component.name.startswith('Wiring'):
                continue
            for j in range(x.component.bRepBodies.count):
                b = x.component.bRepBodies.item(j)
                if not b.isSolid:
                    continue
                tt = tbm.copy(b)
                tbm.transform(tt, x.transform2)
                (mine if x.fullPathName in newp else others).append((x.component.name + ' / ' + b.name, tt))
        hits = []
        for na, ta in mine:
            for nb2, tb in others + [m for m in mine if m[0] != na and not (('dummy' in m[0]) == ('dummy' in na))]:
                if not ta.boundingBox.intersects(tb.boundingBox):
                    continue
                a = tbm.copy(ta)
                tbm.booleanOperation(a, tb, INT)
                v = a.volume * 1000
                if v > 1.0:
                    hits.append('%s x %s: %.1f mm3' % (na, nb2, v))
        print('ชน: %s' % (hits if hits else 'ไม่มี'))
        if hits:
            raise RuntimeError('ชน: ย้อนกลับ ไม่ save')
        design.attributes.add('autoDrommate', TAG, '1')
        app.activeDocument.save('autoDrommate: front cover magnet posts (70,114)(175,114) separate printed parts + M3x8 and nut (150)')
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
    # ภาพ
    try:
        vp = app.activeViewport
        cam = vp.camera
        cam.target = M(122, 114, 85)
        cam.eye = M(122, -40, 230)
        cam.upVector = adsk.core.Vector3D.create(0, 0, 1)
        cam.isSmoothTransition = False
        vp.camera = cam
        vp.refresh()
        vp.saveAsImageFile(RESULT_PREFIX + '_iso.png', 1600, 1000)
    except Exception:
        print('[ภาพไม่ได้] ' + traceback.format_exc().splitlines()[-1])
