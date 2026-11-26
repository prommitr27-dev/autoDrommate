# งาน 151 (2026-11-26): เสาแม่เหล็กฝาหน้า 2 ต้น (70,114) (175,114) → ชิ้นพิมพ์แยก สวมเบ้าใต้หลังคา + น็อต M3 แนวนอน
#   Joo: "แยกเลยครับ" (ยึดด้วย M3 + น็อตตัวเมียได้)
#   งาน 150 (น็อตจากบนหลังคา) ย้อนกลับ: หัวน็อตชนฐานเซอร์โว Pan-Tilt เดิม (x 68–182 y 37–117 z 115–145) ที่วางทับหลังคา
#   อีก 6 ต้นติดผนังฝาอยู่แล้ว → คงไว้
# แบบ:
#   ฝา: ตัดเสาเดิมออก (Ø12.2 z 53–112.6); เพิ่มเบ้า Ø18 รู Ø12.4 ลึก 12 (z 100.6–112.6) งอกจากใต้หลังคา
#       ตัดเบ้าที่ y 120 (รอยต่อฝาหน้า/หลัง); รู M3 Ø3.2 แนว x ทะลุเบ้าที่ z 105.6 (ต่ำกว่าแผ่นลิ้น x 54–66 z 109.6–112.6)
#       พิมพ์ฝาคว่ำ → เบ้างอกขึ้นจากหลังคา ไม่ต้อง support; รู Ø3.2 แนวนอนสะพานสั้น
#   เสา (ชิ้นพิมพ์แยก): Ø12 z 54–112.6 (58.6), หลุมแม่เหล็ก Ø8.2 ลึก 3.1 ปลายล่าง, รู Ø3.2 แนว x ที่ z 105.6
#       พิมพ์ตั้ง ปลายบนลงเตียง ไม่ต้อง support
#   ยึด: M3x25 [เบ้า 18 + น็อต 2.4 + เผื่อ] + น็อตตัวเมีย M3 ด้านนอกเบ้า ขันได้ตอนยกฝาออก
# ตรวจชน > 1 mm3 = ย้อนกลับ ไม่ save
import math, traceback
TAG = 'cover_posts_socket_v1'
POSTS = [(70.0, 114.0), (175.0, 114.0)]
ZB, ZR, ROOF_T, SPLIT_Y = 54.0, 112.6, 2.4, 120.0
POST_D, MAG_D, MAG_H = 12.0, 8.2, 3.1
SOCK_OD, SOCK_ID, SOCK_H = 18.0, 12.4, 12.0
BZ, HOLE_D, BOLT_L = 105.6, 3.2, 25.0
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

def xcyl(x0, x1, y, z, d):
    return tbm.createCylinderOrCone(M(x0, y, z), d / 20.0, M(x1, y, z), d / 20.0)

def box(x0, y0, z0, x1, y1, z1):
    return tbm.createBox(adsk.core.OrientedBoundingBox3D.create(
        M((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), adsk.core.Vector3D.create(1, 0, 0), adsk.core.Vector3D.create(0, 1, 0),
        abs(x1 - x0) / 10.0, abs(y1 - y0) / 10.0, abs(z1 - z0) / 10.0))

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
elif design.attributes.itemByName('autoDrommate', 'cover_posts_separate_v1'):
    print('งาน 150 save ไปแล้ว: ไม่ทำซ้อน')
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
            raise RuntimeError('Cover_Front transform ไม่ใช่ identity: ไม่ทำ')
        top = cb.boundingBox.maxPoint.z * 10
        print('Cover_Front เดิม %s  %.0f mm3' % (mm_bb(cb.boundingBox), cb.volume * 1000))
        if abs(top - (ZR + ROOF_T)) > 0.05:
            raise RuntimeError('หลังคาบนสุด z %.2f ไม่ใช่ %.1f: ไม่ทำ' % (top, ZR + ROOF_T))
        ap, mat = cb.appearance, cb.material
        t = tbm.copy(cb)
        for (x, y) in POSTS:
            tbm.booleanOperation(t, zcyl(x, y, ZB - 1.0, ZR, POST_D + 0.2), DIF)
            s = zcyl(x, y, ZR - SOCK_H, ZR + 0.01, SOCK_OD)
            tbm.booleanOperation(s, box(x - 20, y - 20, ZR - SOCK_H - 1, x + 20, SPLIT_Y, ZR + 1), INT)
            tbm.booleanOperation(t, s, UNI)
            tbm.booleanOperation(t, zcyl(x, y, ZR - SOCK_H - 1, ZR, SOCK_ID), DIF)
            tbm.booleanOperation(t, xcyl(x - SOCK_OD, x + SOCK_OD, y, BZ, HOLE_D), DIF)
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
        print('Cover_Front ใหม่ %.0f mm3 (ตัดเสา 2 ต้น + เบ้า Ø18 ลึก 12 + รู M3 แนวนอน)' % (nb.volume * 1000))
        posts = []
        for (x, y) in POSTS:
            p = zcyl(x, y, ZB, ZR, POST_D)
            tbm.booleanOperation(p, zcyl(x, y, ZB - 1.0, ZB + MAG_H, MAG_D), DIF)
            tbm.booleanOperation(p, xcyl(x - 8, x + 8, y, BZ, HOLE_D), DIF)
            posts.append(('Cover_Post_%s (%.0f,%.0f) D12x58.6 magnet post, M3 cross bolt' % ('L' if x < 125 else 'R', x, y), p))
        pocc = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        pocc.component.name = 'Cover_Posts (printed, separate) v1'
        pb = add_bodies(pocc.component, posts, ap)
        for b in pb:
            try:
                b.material = mat
            except Exception:
                pass
        sap = design.appearances.itemByName('AD stand-in (not a made part)')
        dummies = []
        h = SOCK_OD / 2
        for (x, y) in POSTS:
            dummies.append(('M3x25 socket head bolt head D5.5x3 [ISO 4762] @(%.0f,%.0f)' % (x, y), xcyl(x - h - 3.0, x - h, y, BZ, 5.5)))
            dummies.append(('M3x25 bolt shank D3 [ISO 4762] @(%.0f,%.0f)' % (x, y), xcyl(x - h, x - h + BOLT_L, y, BZ, 3.0)))
            dummies.append(('M3 hex nut AF5.5x2.4 [ISO 4032, round approx D5.5] @(%.0f,%.0f)' % (x, y), xcyl(x + h, x + h + 2.4, y, BZ, 5.5)))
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
        # ตรวจเบ้าใหม่ของฝากับทุกชิ้นด้วย (เฉพาะส่วนเบ้า)
        socks = []
        for (x, y) in POSTS:
            s = zcyl(x, y, ZR - SOCK_H, ZR, SOCK_OD)
            tbm.booleanOperation(s, box(x - 20, y - 20, ZR - SOCK_H - 1, x + 20, SPLIT_Y, ZR + 1), INT)
            tbm.booleanOperation(s, zcyl(x, y, ZR - SOCK_H - 1, ZR + 1, SOCK_ID), DIF)
            socks.append(('new socket @(%.0f,%.0f)' % (x, y), s))
        hits = []
        checks = [(na, ta, others) for na, ta in mine]
        checks += [(na, ta, [o for o in others if not o[0].startswith('Cover_Front')]) for na, ta in socks]
        for na, ta, pool in checks:
            if 'dummy' in na or 'bolt' in na or 'nut' in na:
                pool = pool + [m for m in mine if 'Cover_Post' in m[0] and False]
            for nb2, tb in pool:
                if not ta.boundingBox.intersects(tb.boundingBox):
                    continue
                a = tbm.copy(ta)
                tbm.booleanOperation(a, tb, INT)
                v = a.volume * 1000
                if v > 1.0:
                    hits.append('%s x %s: %.1f mm3' % (na, nb2, v))
        for na, ta in mine:
            if 'Cover_Post' not in na:
                for nb2, tb in mine:
                    if 'Cover_Post' in nb2:
                        a = tbm.copy(ta)
                        tbm.booleanOperation(a, tb, INT)
                        if a.volume * 1000 > 1.0:
                            hits.append('%s x %s: %.1f mm3' % (na, nb2, a.volume * 1000))
        print('ชน: %s' % (hits if hits else 'ไม่มี'))
        if hits:
            raise RuntimeError('ชน: ย้อนกลับ ไม่ save')
        design.attributes.add('autoDrommate', TAG, '1')
        app.activeDocument.save('autoDrommate: front cover magnet posts separate, socket + M3x25 cross bolt (151)')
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
        cam.target = M(122, 114, 95)
        cam.eye = M(122, 300, 20)
        cam.upVector = adsk.core.Vector3D.create(0, 0, 1)
        cam.isSmoothTransition = False
        vp.camera = cam
        vp.refresh()
        vp.saveAsImageFile(RESULT_PREFIX + '_under.png', 1600, 1000)
    except Exception:
        print('[ภาพไม่ได้] ' + traceback.format_exc().splitlines()[-1])
