# งาน 152 (2026-11-26): ที่ยึด ToF 4 ตัว จากขนาด Pololu → บอร์ดจีน "VL53L0/1XV2" ที่ซื้อจริง (NEXT_STEPS J1b)
#   แบบมิติจากหน้าร้าน (Joo ส่งรูป 2026-11-26) [สเปก]: PCB ยาว 25 (ตัวบอร์ด 16 + หูสองข้าง) สูง 10.7, รู Ø3 x2 ห่าง 20 อยู่บนแนวกลางความสูง,
#   header 6 ขา (VIN GND SCL SDA GPIO1 XSHUT) ขอบล่าง; ช่องมองชิป (2 ช่อง กว้างรวม ~4.1) อยู่กลางแนวยาว เยื้องจากแนวรูไปทางขอบตรงข้าม header ~1.5
#   [ประมาณจากรูป ±0.5]; รุ่น L0X (ม่วง, หน้า) กับ L1X (ดำ, ข้าง) ใช้ลายบอร์ดเดียวกัน → ที่ยึดแบบเดียว
# หน้า (Skirt_FL / Skirt_FR, แผงหน้า y 0–2.4, บอร์ดหลังแผง มองไป −y): ชิปที่ x 39 / 211 z 35.5 เหมือนเดิม
#   บอร์ดตั้ง (แนวยาวตาม z) เพราะนอนยาว 25 จะล้ำวงแหวนมุม R15; header ด้านในหุ่น → แนวรู x 40.5 / 209.5, รูที่ z 25.5 / 45.5
# ข้าง (Skirt_RL ผิวใน x 25 / Skirt_RR ผิวใน x 225, มองออกข้าง): ชิปที่ y 168 z 17.5 (สูงจากพื้น 27.5) เหมือนเดิม
#   บอร์ดนอน (แนวยาวตาม y) เพราะตั้งจะลงถึง z 5; header ด้านล่าง → แนวรู z 16, รูที่ y 158 / 178
# ทุกจุด: อุดช่องมอง/รู Ø2.2 เดิม, ตัดเสา Ø5 เดิม; เสาใหม่ Ø6 สูง 3 (กันชิปแตะผนัง) รู Ø3.2 ทะลุผนัง + หัวจม 90° ด้านนอก;
#   ยึด M3x10 หัวจม [ผนัง 2.4 + เสา 3 + PCB 1.6 + น็อต 2.4 = 9.4] + น็อตตัวเมียหลังบอร์ด; ช่องมอง 9 x 11 (ด้านสั้นตามแนวกว้างบอร์ด) ศูนย์ที่ชิป
#   [ช่องชิปกว้าง ~4.1 + กรวย 25–27° ที่ระยะ 5.4 ขยาย ~1.2/ข้าง + เผื่อตำแหน่งชิป ±1]
# ตรวจชน: บอร์ด/น็อต/เสาใหม่ กับทุกชิ้น > 1 mm3 = ย้อนกลับ ไม่ save; ปลั๊ก header แค่รายงาน
import math, traceback
TAG = 'tof_mounts_v2_board_v1'
T = 2.4
BL, BW, BT, HSP, HD = 25.0, 10.7, 1.6, 20.0, 3.2
OFF = 1.5               # ชิปเยื้องจากแนวรูไปทางขอบตรงข้าม header
POST_D, POST_L = 6.0, 3.0
WIN_A, WIN_B = 9.0, 11.0   # (ตามแนวกว้างบอร์ด, ตามแนวยาวบอร์ด)
FRONT = [('Skirt_FL', 39.0, +1, 'L'), ('Skirt_FR', 211.0, -1, 'R')]   # (body, x ชิป, ทิศ header +x/−x)
FZ = 35.5
SIDE = [('Skirt_RL', 25.0, +1, 'LEFT'), ('Skirt_RR', 225.0, -1, 'RIGHT')]  # (body, ผิวใน x, ทิศเข้าใน)
SY, SZ = 168.0, 17.5
OLD_F = dict(w=12.0, h=7.0, zc=35.5, sp=12.7, hz=35.5 + 12.7 / 2 - 2.5)
OLD_S = dict(w=12.0, h=7.0, zc=17.5, sp=12.7, hz=17.5 + 12.7 / 2 - 2.5)
RC_L, RC_R, RO, RI = (37.6, 15.0), (212.4, 15.0), 15.0, 12.6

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

def box(x0, y0, z0, x1, y1, z1):
    return tbm.createBox(adsk.core.OrientedBoundingBox3D.create(
        M((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), adsk.core.Vector3D.create(1, 0, 0), adsk.core.Vector3D.create(0, 1, 0),
        abs(x1 - x0) / 10.0, abs(y1 - y0) / 10.0, abs(z1 - z0) / 10.0))
def cyl(p0, p1, d):
    return tbm.createCylinderOrCone(M(*p0), d / 20.0, M(*p1), d / 20.0)
def cone(p0, d0, p1, d1):
    return tbm.createCylinderOrCone(M(*p0), d0 / 20.0, M(*p1), d1 / 20.0)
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

def front_wall():
    # ผนังหน้าจริง: ตรง y 0–2.4 ระหว่างศูนย์มุม + วงแหวน R12.6–15 ที่มุม (job 141)
    w = box(RC_L[0], 0.0, 5.0, RC_R[0], T, 54.0)
    for (cx, cy) in (RC_L, RC_R):
        r = cyl((cx, cy, 5.0), (cx, cy, 54.0), 2 * RO)
        D(r, cyl((cx, cy, 4.0), (cx, cy, 55.0), 2 * RI))
        U(w, r)
    return w

def find(name):
    for occ in root.allOccurrences:
        b = occ.component.bRepBodies.itemByName(name)
        if b:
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

if design.attributes.itemByName('autoDrommate', TAG):
    print('ทำไปแล้ว (ข้าม)')
else:
    start = tl.markerPosition
    try:
        edits, dums, plugs, newposts = {}, [], [], []
        fw = front_wall()
        # ---------- หน้า ----------
        for (bn, xc, hs, tag) in FRONT:
            occ, c, b = find(bn)
            if not occ.transform2.isEqualTo(adsk.core.Matrix3D.create()):
                raise RuntimeError(bn + ' transform ไม่ใช่ identity')
            t = tbm.copy(b)
            o = OLD_F
            fill = box(xc - o['sp'] / 2 - 1.3, 0.0, o['zc'] - o['h'] / 2 - 0.1, xc + o['sp'] / 2 + 1.3, T, o['hz'] + 1.3)
            U(t, X(fill, tbm.copy(fw)))
            for dx in (-o['sp'] / 2, o['sp'] / 2):
                tool = cyl((xc + dx, T, o['hz']), (xc + dx, T + 3.1, o['hz']), 5.4)
                D(tool, tbm.copy(fw))
                D(t, tool)
            hx = xc + hs * OFF                       # แนวรู (chip เยื้องออกจาก header)
            for dz in (-HSP / 2, HSP / 2):
                z = FZ + dz
                p = cyl((hx, T - 0.01, z), (hx, T + POST_L, z), POST_D)
                newposts.append((bn, p))
                U(t, tbm.copy(p))
                D(t, cyl((hx, -1.0, z), (hx, T + POST_L + 1.0, z), HD))
                D(t, cone((hx, -0.01, z), 6.4, (hx, 1.6, z), 3.0))
                dums.append(('M3x10 countersunk bolt shank D3 [ISO 10642] front %s z%.1f' % (tag, z), cyl((hx, 1.6, z), (hx, 10.0, z), 3.0)))
                dums.append(('M3 hex nut AF5.5x2.4 [ISO 4032, round approx] front %s z%.1f' % (tag, z), cyl((hx, T + POST_L + BT, z), (hx, T + POST_L + BT + 2.4, z), 5.5)))
            D(t, box(xc - WIN_A / 2, -1.0, FZ - WIN_B / 2, xc + WIN_A / 2, T + 0.01, FZ + WIN_B / 2))
            y0 = T + POST_L
            dums.append(('ToF VL53L0X CJVL53L0XV2 board 25x10.7 [shop drawing] front %s chip x%.0f z%.1f' % (tag, xc, FZ),
                         box(hx - BW / 2, y0, FZ - BL / 2, hx + BW / 2, y0 + BT, FZ + BL / 2)))
            px = hx - hs * 4.0      # แถว header ห่างแนวรู ~4 ไปทาง header
            plugs.append(('ToF front %s header + dupont plug [assumed 2.5x15.2 depth 22]' % tag,
                          box(px - 1.25, y0 + BT, FZ - 7.6, px + 1.25, y0 + BT + 22.0, FZ + 7.6)))
            edits[bn] = (c, b, t)
        # ---------- ข้าง ----------
        for (bn, xi, sgn, tag) in SIDE:
            occ, c, b = find(bn)
            if not occ.transform2.isEqualTo(adsk.core.Matrix3D.create()):
                raise RuntimeError(bn + ' transform ไม่ใช่ identity')
            t = tbm.copy(b)
            xo = xi - sgn * T                         # ผิวนอก
            o = OLD_S
            U(t, box(min(xi, xo), SY - o['sp'] / 2 - 1.3, o['zc'] - o['h'] / 2 - 0.1, max(xi, xo), SY + o['sp'] / 2 + 1.3, o['hz'] + 1.3))
            for dy in (-o['sp'] / 2, o['sp'] / 2):
                D(t, cyl((xi, SY + dy, o['hz']), (xi + sgn * 3.1, SY + dy, o['hz']), 5.4))
            hz = SZ - OFF                              # header ด้านล่าง ชิปเยื้องขึ้น
            for dy in (-HSP / 2, HSP / 2):
                y = SY + dy
                p = cyl((xi - sgn * 0.01, y, hz), (xi + sgn * POST_L, y, hz), POST_D)
                newposts.append((bn, p))
                U(t, tbm.copy(p))
                D(t, cyl((xo - sgn * 1.0, y, hz), (xi + sgn * (POST_L + 1.0), y, hz), HD))
                D(t, cone((xo - sgn * 0.01, y, hz), 6.4, (xo + sgn * 1.6, y, hz), 3.0))
                dums.append(('M3x10 countersunk bolt shank D3 [ISO 10642] side %s y%.0f' % (tag, y), cyl((xo + sgn * 1.6, y, hz), (xo + sgn * 10.0, y, hz), 3.0)))
                xb = xi + sgn * (POST_L + BT)
                dums.append(('M3 hex nut AF5.5x2.4 [ISO 4032, round approx] side %s y%.0f' % (tag, y), cyl((xb, y, hz), (xb + sgn * 2.4, y, hz), 5.5)))
            D(t, box(min(xi, xo) - 1.0, SY - WIN_B / 2, SZ - WIN_A / 2, max(xi, xo) + 1.0, SY + WIN_B / 2, SZ + WIN_A / 2))
            xa, xb2 = xi + sgn * POST_L, xi + sgn * (POST_L + BT)
            dums.append(('ToF VL53L1X board 25x10.7 [shop drawing] side %s low chip y%.0f z%.1f (finds water meter)' % (tag, SY, SZ),
                         box(min(xa, xb2), SY - BL / 2, hz - BW / 2, max(xa, xb2), SY + BL / 2, hz + BW / 2)))
            pz = hz - 4.0
            plugs.append(('ToF side %s header + dupont plug [assumed 2.5x15.2 depth 22]' % tag,
                          box(min(xb2, xb2 + sgn * 22.0), SY - 7.6, pz - 1.25, max(xb2, xb2 + sgn * 22.0), SY + 7.6, pz + 1.25)))
            edits[bn] = (c, b, t)
        # ---------- แทน body จริง ----------
        for bn, (c, b, t) in edits.items():
            v0 = b.volume * 1000
            nb = replace(c, b, t)
            print('%s: %.0f → %.0f mm3' % (bn, v0, nb.volume * 1000))
        # ---------- ชิ้นจำลอง ----------
        sp = None
        for occ in root.occurrences:
            if occ.component.name.startswith('Skirt parts (dummy)'):
                sp = occ.component
        if sp is None:
            raise RuntimeError('ไม่พบ Skirt parts (dummy)')
        for i in range(sp.bRepBodies.count - 1, -1, -1):
            bb = sp.bRepBodies.item(i)
            if bb.name.startswith(('ToF VL53L1X front x', 'ToF VL53L1X side')):
                print('ลบ dummy เดิม: ' + bb.name)
                sp.features.removeFeatures.add(bb)
        bf = sp.features.baseFeatures.add()
        bf.startEdit()
        try:
            for nm, tt in dums:
                sp.bRepBodies.add(tt, bf).name = nm
        finally:
            bf.finishEdit()
        sap = design.appearances.itemByName('AD stand-in (not a made part)')
        if sap:
            for i in range(bf.bodies.count):
                bf.bodies.item(i).appearance = sap
        # ---------- ตรวจชน ----------
        dnames = set(n for n, _ in dums)
        others = []
        for occ in root.allOccurrences:
            if occ.component.name.startswith('Wiring'):
                continue
            for j in range(occ.component.bRepBodies.count):
                b = occ.component.bRepBodies.item(j)
                if not b.isSolid or b.name in dnames:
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
        for bn, p in newposts:
            hard += hits_of('new post in ' + bn, p, skip=(bn,))
        soft = []
        for na, ta in plugs:
            soft += hits_of(na, ta)
        for na, ta in dums:
            if na.startswith('ToF'):
                print('  %s  %s' % (na, mm_bb(ta.boundingBox)))
        print('ปลั๊ก header (แค่รายงาน): %s' % (soft if soft else 'ไม่ชน'))
        print('ชน: %s' % (hard if hard else 'ไม่มี'))
        if hard:
            raise RuntimeError('ชน: ย้อนกลับ ไม่ save')
        design.attributes.add('autoDrommate', TAG, '1')
        app.activeDocument.save('autoDrommate: ToF mounts for bought 25x10.7 boards (holes 20, M3 countersunk + nut) (152)')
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
    for (nm, tgt, eye) in (('front', (39, 0, 35), (10, -120, 70)), ('side', (25, 168, 17), (-120, 200, 60))):
        try:
            vp = app.activeViewport
            cam = vp.camera
            cam.target = M(*tgt)
            cam.eye = M(*eye)
            cam.upVector = adsk.core.Vector3D.create(0, 0, 1)
            cam.isSmoothTransition = False
            vp.camera = cam
            vp.refresh()
            vp.saveAsImageFile(RESULT_PREFIX + '_%s.png' % nm, 1600, 1000)
        except Exception:
            print('[ภาพไม่ได้] ' + traceback.format_exc().splitlines()[-1])
