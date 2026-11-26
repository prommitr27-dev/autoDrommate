# งาน 141 (2026-11-26, แก้จาก 139 ที่ย้อนกลับเพราะชน): ฐานล่างมุมโค้ง R15 (Joo: "ฐานล่างหุ่นมันเหลี่ยมไป" → เลือก "โค้ง 15 มม.")
# กรอบนอกฐาน x 22.6–227.4, y 0–250 → สี่เหลี่ยมมุมมน R15 (ศูนย์มุม (37.6,15) (212.4,15) (37.6,235) (212.4,235))
# 1) ทุกชิ้นตัดส่วนที่อยู่นอก R15 ออก; ผนังมุมใหม่ = วงแหวน R12.6–R15 (หนา 2.4 เท่าผนังกระโปรง) z 0–54 เป็นของ Skirt_xx
#    ชิ้นอื่น (พื้น A/B, ชั้นหน้า/ท้าย, ฝาแบต) ตัดหลบวงแหวน; FR ตัดวงแหวนที่ y ≤ 12.95 (หลบที่ยึด N20), RR ที่ y ≤ 246 (ใต้ฝาแบต ฝาถอดออกทาง +y ได้)
# 2) ToF หน้า: บอร์ดเดิม x 34.5 / 215.75 ล้ำวงแหวน → ย้ายเป็น x 39 / 211 (สมมาตร) ช่องมอง 12x7, เสา Ø5, รู Ø2.2 แบบเดิม
#    ช่องมองใหม่คร่อมปลายกระจัง → ตัดกระจังเหลือ x 49–201 แล้วย้ายเนื้อปลายกระจัง (x 43.5–49 / 201–206.5) ไปรวมกับ Skirt_FL / FR
# 3) IR TCRT5000: เดิม (30,7.6)/(220,7.6) แกนยาวตาม y ปลอกล้ำวงแหวน → หมุนแกนยาวตาม x ที่ (34.4, 8.0)/(215.6, 8.0)
#    หลบ: ปีกฝาแปรง x 40–210 (เหนือพื้น), ที่ยึดหัวแปรง y ≥ 11.8, ที่ยึด N20 y ≥ 13, รูหูฝาแปรง x 43 / 207
# 4) แม่เหล็กฝาแบตขวา x 221 ทะลุมุมโค้ง → ย้ายเป็น x 212; บ่ากระโปรงท้ายขวาต่อยาว x 207–217 (z 15–50, เหนือพื้น B)
# แก้จาก 139: (ก) วงแหวนเริ่ม z 5 (ใต้ z 5 พื้นเป็นผนังมุมเอง ตัดแค่นอก R15) เพราะมุม IR ใหม่ล้ำวงแหวน 0.5 mm3
#   (ข) ตรวจชนใส่ transform ของ occurrence (139 อ่านล้อ/มอเตอร์ 'Body1' ที่พิกัดของ component เอง จึงเห็นชนปลอมที่มุมหน้า)
# ทำบน temp body ให้ครบก่อน แล้วจึงแทน body จริง; ตรวจชนเฉพาะย่านที่แก้; ชน > 0.5 mm3 = ย้อน timeline ไม่ save
import traceback
TAG = 'round_base_r15_v1'
X0, X1, Y0, Y1 = 22.6, 227.4, 0.0, 250.0
R, RI, ZR0, ZR1 = 15.0, 12.6, 5.0, 54.0
CORNERS = [  # (cx, cy, sx, sy, skirt, ring y clip)
    (X0 + R, Y0 + R, -1, -1, 'Skirt_FL', None),
    (X1 - R, Y0 + R, 1, -1, 'Skirt_FR', (Y0, 12.95)),
    (X0 + R, Y1 - R, -1, 1, 'Skirt_RL', None),
    (X1 - R, Y1 - R, 1, 1, 'Skirt_RR', (Y1 - R, 246.0)),
]
OTHERS = ['Floor_A', 'Floor_B', 'Deck_Front', 'Deck_Rear', 'Battery_Door']
TOF_OLD = {'Skirt_FL': 34.5, 'Skirt_FR': 215.75}
TOF_NEW = {'Skirt_FL': 39.0, 'Skirt_FR': 211.0}
TOF_ZC, TOF_W, TOF_H, TOF_HOLE, TOF_SP, T = 35.5, 17.8, 12.7, 2.2, 12.7, 2.4
ZH = TOF_ZC + TOF_H / 2 - 2.5
GR_CUT = {'Skirt_FL': (43.4, 49.0), 'Skirt_FR': (201.0, 206.6)}
IR_OLD = [(30.0, 7.6), (220.0, 7.6)]
IR_NEW = [('LEFT', 34.4, 8.0), ('RIGHT', 215.6, 8.0)]
SENS_L, SENS_W, SENS_H, FIT, WALL, Z_FACE = 10.2, 5.8, 7.0, 0.1, 1.2, -2.0
MAG_D, MAG_Z, MAG_OLD, MAG_NEW = 6.2, 30.0, 221.0, 212.0

design = adsk.fusion.Design.cast(app.activeProduct)
if design is None:
    raise RuntimeError('เอกสารที่เปิดอยู่ไม่ใช่แบบหุ่น (Design): ไม่ทำอะไร')
root = design.rootComponent
tl = design.timeline
tbm = adsk.fusion.TemporaryBRepManager.get()
UNI = adsk.fusion.BooleanTypes.UnionBooleanType
DIF = adsk.fusion.BooleanTypes.DifferenceBooleanType
INT = adsk.fusion.BooleanTypes.IntersectionBooleanType
def P(x, y, z): return adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)
def box(x0, y0, z0, x1, y1, z1):
    x0, x1 = min(x0, x1), max(x0, x1); y0, y1 = min(y0, y1), max(y0, y1)
    ctr = adsk.core.Point3D.create((x0 + x1) / 20.0, -(y0 + y1) / 20.0, (z0 + z1) / 20.0)
    return tbm.createBox(adsk.core.OrientedBoundingBox3D.create(ctr, adsk.core.Vector3D.create(1, 0, 0),
                         adsk.core.Vector3D.create(0, 1, 0), (x1 - x0) / 10.0, (y1 - y0) / 10.0, (z1 - z0) / 10.0))
def zcyl(x, y, z0, z1, r): return tbm.createCylinderOrCone(P(x, y, z0), r / 10.0, P(x, y, z1), r / 10.0)
def ycyl(x, y0, y1, z, d): return tbm.createCylinderOrCone(P(x, y0, z), d / 20.0, P(x, y1, z), d / 20.0)
def op(a, b, t, what):
    if not tbm.booleanOperation(a, b, t):
        raise RuntimeError('boolean ไม่สำเร็จ: ' + what)
    return a
def U(a, *bs):
    for b in bs:
        op(a, b, UNI, 'union')
    return a
def D(a, *bs):
    for b in bs:
        op(a, b, DIF, 'cut')
    return a
def find(name):
    for occ in root.allOccurrences:
        b = occ.component.bRepBodies.itemByName(name)
        if b:
            return occ.component, b
    raise RuntimeError('ไม่พบ body ' + name)
def find_comp(prefix):
    for occ in root.allOccurrences:
        if occ.component.name.startswith(prefix):
            return occ.component
    raise RuntimeError('ไม่พบ component ' + prefix)
def vol(b): return b.volume * 1000.0
def outer(c):            # ส่วนนอก R15 ของมุม c (ไว้ตัดทิ้ง)
    cx, cy, sx, sy = c[:4]
    t = box(cx, cy, -20, cx + sx * 30, cy + sy * 30, 80)
    return D(t, zcyl(cx, cy, -21, 81, R))
def ring(c):             # ผนังมุม R12.6–R15 z 0–54 (ของกระโปรง)
    cx, cy, sx, sy, _, clip = c
    t = D(zcyl(cx, cy, ZR0, ZR1, R), zcyl(cx, cy, ZR0 - 1, ZR1 + 1, RI))
    ex, ey = (X0 if sx < 0 else X1), (Y0 if sy < 0 else Y1)
    k = box(cx, cy, ZR0 - 1, ex, ey, ZR1 + 1) if clip is None else box(cx, clip[0], ZR0 - 1, ex, clip[1], ZR1 + 1)
    return op(t, k, INT, 'ring clip')
def tof_cut_tools(xc):
    return [box(xc - 6, -1, TOF_ZC - 3.5, xc + 6, T + 1, TOF_ZC + 3.5)] + \
           [ycyl(xc + dx, -1, T + 4, ZH, TOF_HOLE) for dx in (-TOF_SP / 2, TOF_SP / 2)]
def tof_posts(xc):
    return [ycyl(xc + dx, T - 0.01, T + 3, ZH, 5.0) for dx in (-TOF_SP / 2, TOF_SP / 2)]
def replace(c, old, tmp):
    nm, ap, mat = old.name, None, None
    try: ap = old.appearance
    except Exception: pass
    try: mat = old.material
    except Exception: pass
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
            try: setattr(nb, attr, v)
            except Exception: pass
    return nb
def bb_str(b):
    k = b.boundingBox
    return 'x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (k.minPoint.x * 10, k.maxPoint.x * 10, -k.maxPoint.y * 10, -k.minPoint.y * 10, k.minPoint.z * 10, k.maxPoint.z * 10)

def clashes():
    REG = [(X0 - 3, -3, -5, X0 + 30, 30, 60), (X1 - 30, -3, -5, X1 + 3, 30, 60),
           (X0 - 3, Y1 - 30, -5, X0 + 30, Y1 + 3, 60), (X1 - 40, Y1 - 30, -5, X1 + 3, Y1 + 3, 60),
           (40, -3, 5, 55, 20, 56), (195, -3, 5, 210, 20, 56)]
    allb = []
    for o in root.allOccurrences:
        if o.component.name.startswith('Wiring'):
            continue
        for j in range(o.component.bRepBodies.count):
            b = o.component.bRepBodies.item(j)
            t = tbm.copy(b)
            tbm.transform(t, o.transform2)          # พิกัดหุ่น (occurrence ซ้อน)
            allb.append((o.component.name + ' / ' + b.name, t))
    for j in range(root.bRepBodies.count):
        b = root.bRepBodies.item(j)
        allb.append(('root / ' + b.name, tbm.copy(b)))
    hits = {}
    for rg in REG:
        rbox = box(*rg)
        inr = []
        for (bn, w) in allb:
            if not w.boundingBox.intersects(rbox.boundingBox):
                continue
            t = tbm.copy(w)
            try:
                tbm.booleanOperation(t, tbm.copy(rbox), INT)
                if t.volume > 1e-6:
                    inr.append((bn, t))
            except Exception:
                pass
        for i in range(len(inr)):
            for j in range(i + 1, len(inr)):
                (n1, t1), (n2, t2) = inr[i], inr[j]
                if not t1.boundingBox.intersects(t2.boundingBox):
                    continue
                x = tbm.copy(t1)
                try:
                    tbm.booleanOperation(x, tbm.copy(t2), INT)
                    v = x.volume * 1000
                    if v > 0.5:
                        key = tuple(sorted((n1, n2)))
                        hits[key] = max(hits.get(key, 0), v)
                except Exception:
                    pass
    return hits

if design.attributes.itemByName('autoDrommate', TAG):
    print('ทำไปแล้ว (ข้าม)')
else:
    start = tl.markerPosition
    try:
        base = clashes()
        print('ชนเดิมก่อนแก้ (ไม่นับ): %s' % (['%s x %s: %.1f' % (a, b, v) for (a, b), v in base.items()] or 'ไม่มี'))
        new = {}   # name -> (comp, old body, temp)
        def get(name):
            if name not in new:
                c, b = find(name)
                new[name] = (c, b, tbm.copy(b))
            return new[name][2]
        # --- ก่อนตัดมุม: อุดของเดิมที่ต้องย้าย
        cG, bG = find('Front_Grille')
        gr = get('Front_Grille')
        for sk in ('Skirt_FL', 'Skirt_FR'):
            s = get(sk)
            xo = TOF_OLD[sk]
            U(s, box(xo - 8.0, 0.0, TOF_ZC - 3.6, xo + 8.0, T, ZH + 1.6))                 # อุดช่องมอง + รูเดิม (ในแผงหนา 2.4)
            lo, hi = (25.01, 43.49) if sk == 'Skirt_FL' else (206.51, 224.99)
            D(s, box(lo, T + 0.01, ZH - 3.0, hi, T + 3.2, ZH + 3.0))                       # ตัดเสาเดิม
            g0, g1 = GR_CUT[sk]
            piece = op(tbm.copy(bG), box(g0, -1, 5, g1, 25, 60), INT, 'grille end')     # ปลายกระจัง → กระโปรง
            U(s, piece)
            D(gr, box(g0, -1, 5, g1, 25, 60))
        rr = get('Skirt_RR')
        U(rr, ycyl(MAG_OLD, 242.8, 246.0, MAG_Z, MAG_D))                                   # อุดรูแม่เหล็กเดิม
        U(rr, box(MAG_NEW - 5.0, 242.4, 15.0, 217.05, 246.0, 50.0))                        # บ่าต่อยาว
        door = get('Battery_Door')
        U(door, ycyl(MAG_OLD, 246.0, 249.1, MAG_Z, MAG_D))
        fa = get('Floor_A')
        hx, hy = 2.9 + FIT, 5.1 + FIT                                                      # ของเดิม: แกนยาวตาม y
        for (x, y) in IR_OLD:
            U(fa, box(x - hx, y - hy, 0.0, x + hx, y + hy, 5.0))                           # อุดรูในพื้น (พื้นหนา 0–5)
            D(fa, box(x - hx - WALL - 0.05, y - hy - WALL - 0.05, Z_FACE - 0.1, x + hx + WALL + 0.05, y + hy + WALL + 0.05, 0.0))  # ตัดปลอกใต้พื้น
        # --- ตัดมุม + ผนังวงแหวน
        for c in CORNERS:
            o = outer(c); rg = ring(c)
            cut = U(tbm.copy(o), tbm.copy(rg))
            for nm in OTHERS:
                t = get(nm)
                if t.boundingBox.intersects(cut.boundingBox):
                    D(t, tbm.copy(cut))
            s = get(c[4])
            D(s, tbm.copy(o))
            U(s, tbm.copy(rg))
        # --- ของใหม่
        for sk in ('Skirt_FL', 'Skirt_FR'):
            s = get(sk)
            xc = TOF_NEW[sk]
            U(s, *tof_posts(xc))
            D(s, *tof_cut_tools(xc))
        D(rr, ycyl(MAG_NEW, 242.9, 246.1, MAG_Z, MAG_D))
        D(door, ycyl(MAG_NEW, 245.9, 249.1, MAG_Z, MAG_D))
        ax, ay = SENS_L / 2 + FIT, SENS_W / 2 + FIT                                        # ใหม่: แกนยาวตาม x
        for (_, x, y) in IR_NEW:
            U(fa, box(x - ax - WALL, y - ay - WALL, Z_FACE, x + ax + WALL, y + ay + WALL, 0.01))
            D(fa, box(x - ax, y - ay, Z_FACE - 0.1, x + ax, y + ay, 5.1))
        # --- แทน body จริง
        for nm, (c, b, t) in new.items():
            v0 = vol(b)
            nb = replace(c, b, t)
            print('%-13s %+8.0f mm3  %s' % (nm, vol(nb) - v0, bb_str(nb)))
        # --- ชิ้นจำลอง
        ap = design.appearances.itemByName('AD stand-in (not a made part)')
        def redo_dummies(cprefix, drop, add):
            dc = find_comp(cprefix)
            rm = [dc.bRepBodies.item(i) for i in range(dc.bRepBodies.count) if any(dc.bRepBodies.item(i).name.startswith(d) for d in drop)]
            if len(rm) != len(add):
                raise RuntimeError('%s: พบของเดิม %d ชิ้น คาด %d' % (cprefix, len(rm), len(add)))
            for b in rm:
                dc.features.removeFeatures.add(b)
            bf = dc.features.baseFeatures.add()
            bf.startEdit()
            try:
                for (n, s) in add:
                    dc.bRepBodies.add(s, bf).name = n
            finally:
                bf.finishEdit()
            out = []
            for (n, _) in add:
                b = dc.bRepBodies.itemByName(n)
                if ap:
                    b.appearance = ap
                out.append(b)
            return out
        dums = []
        dums += redo_dummies('Skirt parts (dummy)', ['ToF VL53L1X front x', 'magnet door x221', 'magnet skirt x221'],
                             [('ToF VL53L1X front x%.0f' % TOF_NEW[k], box(TOF_NEW[k] - TOF_W / 2, T + 3, TOF_ZC - TOF_H / 2, TOF_NEW[k] + TOF_W / 2, T + 4.6, TOF_ZC + TOF_H / 2)) for k in ('Skirt_FL', 'Skirt_FR')] +
                             [('magnet door x%.0f' % MAG_NEW, ycyl(MAG_NEW, 246.0, 249.0, MAG_Z, 6.0)), ('magnet skirt x%.0f' % MAG_NEW, ycyl(MAG_NEW, 243.0, 246.0, MAG_Z, 6.0))])
        dums += redo_dummies('IR sensors (dummy)', ['TCRT5000'],
                             [('TCRT5000 IR tape sensor FRONT %s (bare 10.2x5.8x7, long axis x)' % s, box(x - SENS_L / 2, y - SENS_W / 2, Z_FACE, x + SENS_L / 2, y + SENS_W / 2, Z_FACE + SENS_H)) for (s, x, y) in IR_NEW])
        for b in dums:
            print('dummy %-62s %s' % (b.name, bb_str(b)))
        after = clashes()
        hits = {k: v for k, v in after.items() if v > base.get(k, 0.0) + 0.5}
        print('ชนใหม่: %s' % (['%s x %s: %.1f mm3' % (a, b, v) for (a, b), v in hits.items()] if hits else 'ไม่มี'))
        if hits:
            raise RuntimeError('มีชิ้นชนกัน: ย้อนกลับ ไม่ save')
        design.attributes.add('autoDrommate', TAG, '1')
        app.activeDocument.save('autoDrommate: lower base corners R15, ToF/IR/magnet moved inward (141)')
        print('saved')
    except Exception:
        print('[ERROR]\n' + traceback.format_exc())
        try:
            tl.markerPosition = start
            tl.deleteAllAfterMarker()
            print('[ย้อน timeline กลับ %d แล้ว ไม่ save]' % start)
        except Exception:
            print('[ย้อน timeline ไม่สำเร็จ]\n' + traceback.format_exc())
        raise

# --- ภาพ (ซ่อนฝา/ของตกแต่งชั่วคราว แล้วเปิดคืน ไม่ save)
HIDE = ('Cover_Front', 'Cover_Rear', 'Old PanTilt', 'Cover parts', 'Face_Plate', 'Eye_', 'Fan_Cover', 'Stripe_')
hidden = []
for o in root.occurrences:
    if any(o.component.name.startswith(k) for k in HIDE) and o.isLightBulbOn:
        o.isLightBulbOn = False
        hidden.append(o)
vp = app.activeViewport
try:
    for tag, tgt, eye, up in (('front_iso', P(125, 60, 25), P(-60, -170, 140), (0, 0, 1)),
                              ('rear_iso', P(125, 190, 25), P(320, 420, 140), (0, 0, 1)),
                              ('top', P(125, 125, 30), P(125, 125, 420), (0, 1, 0)),
                              ('fl_corner', P(37, 15, 25), P(-25, -45, 70), (0, 0, 1)),
                              ('rr_corner', P(212, 235, 30), P(275, 300, 80), (0, 0, 1)),
                              ('bottom_front', P(125, 30, 0), P(125, -40, -160), (0, 1, 0))):
        cam = vp.camera
        cam.target = tgt
        cam.eye = eye
        cam.upVector = adsk.core.Vector3D.create(up[0], -up[1], up[2])
        cam.isFitView = False
        vp.camera = cam
        vp.refresh()
        adsk.doEvents()
        vp.saveAsImageFile(RESULT_PREFIX + '_%s.png' % tag, 1600, 1000)
        print('ภาพ', tag)
finally:
    for o in hidden:
        o.isLightBulbOn = True
    print('เปิดคืนแล้ว')
