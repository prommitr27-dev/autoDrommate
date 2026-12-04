# งาน 227 (2026-12-04) อ่านอย่างเดียว ไม่แก้แบบ ไม่ save: หาที่ว่างบน Floor_A สำหรับบอร์ดโมดูล TCRT5000 2 แผ่น
# เหตุ: เปลี่ยน IR มุมหน้าจากตัวเปล่าเป็นโมดูลสีน้ำเงิน 4 ขา (AO/DO/pot, Joo อนุมัติ 2026-12-03/04)
#   ตัวเซนเซอร์ TCRT5000 ถอดจากบอร์ด ต่อสาย 4 เส้นไปใส่ช่องเดิมในพื้น (job 123/141 ที่ (34.4, 8.0) / (215.6, 8.0))
#   บอร์ด 32 x 14 [สเปก ผู้ขาย, รอวัดจริง] วางที่ไหนก็ได้ที่ว่างใกล้มุม → งานนี้หาที่ว่าง
# ขอบเขตบอร์ดที่ใช้หา (ENV) [สมมติ รอวัดของจริง]: ยาว 32 + เผื่อสาย/หัวขา 6 ทั้งสองปลาย = 44, กว้าง 14 + 2 = 16,
#   สูงจากผิวพื้น z 5.2 ถึง 21.2 (ขารอง 2 + PCB 1.6 + trimpot ~10 + เผื่อ)
# เงื่อนไขผ่าน: (1) ไม่ชน body ใดเลย (ยกเว้นสาย Wiring* และ dummy TCRT5000 → รายงานแยก)
#               (2) ใต้จุดกลางมีพื้น Floor_A เต็ม (ทรงกระบอก Ø7 z 0.5–4.5 อยู่ในเนื้อ ≥ 98%) ไว้เจาะรู M3 + หัวจมใต้พื้น
import traceback, time, math
app = adsk.core.Application.get()
design = adsk.fusion.Design.cast(app.activeProduct)
root = design.rootComponent
tbm = adsk.fusion.TemporaryBRepManager.get()
INT = adsk.fusion.BooleanTypes.IntersectionBooleanType
M = lambda x, y, z: adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)
V = adsk.core.Vector3D.create

ver = app.activeDocument.dataFile.versionNumber
print('version', ver)
if ver != 106:
    print('[หมายเหตุ] เวอร์ชันไม่ใช่ 106 ตามที่คาด แต่งานนี้อ่านอย่างเดียว จึงรันต่อ')

ENV_L, ENV_W, Z0, Z1 = 44.0, 16.0, 5.2, 21.2
IR = {'LEFT': (34.4, 8.0), 'RIGHT': (215.6, 8.0)}
REGION = {'LEFT': (25.0, 125.0), 'RIGHT': (125.0, 225.0)}
Y_RANGE = (0.0, 150.0)
STEP = 2.0
T_LIMIT = 420.0


def box(x0, y0, z0, x1, y1, z1):
    return tbm.createBox(adsk.core.OrientedBoundingBox3D.create(
        M((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), V(1, 0, 0), V(0, 1, 0),
        abs(x1 - x0) / 10.0, abs(y1 - y0) / 10.0, abs(z1 - z0) / 10.0))


def cyl(x, y, z0, z1, d):
    return tbm.createCylinderOrCone(M(x, y, z0), d / 20.0, M(x, y, z1), d / 20.0)


# รวบรวม body ทั้งหมด (proxy ในพิกัดโลก)
bodies = []
floor = None
for o in root.allOccurrences:
    for j in range(o.bRepBodies.count):
        b = o.bRepBodies.item(j)
        if not b.isSolid:
            continue
        cname = o.component.name
        if b.name == 'Floor_A':
            floor = b
        kind = 'wire' if cname.startswith('Wiring') else ('ir' if 'TCRT5000' in b.name else 'solid')
        bodies.append((b, kind, cname))
for j in range(root.bRepBodies.count):
    b = root.bRepBodies.item(j)
    if b.isSolid:
        bodies.append((b, 'solid', 'root'))
print('bodies', len(bodies), 'Floor_A', 'พบ' if floor else 'ไม่พบ')
cache = {}


def hits(t, kinds):
    out = []
    for (b, kind, cname) in bodies:
        if kind not in kinds or b is floor:
            continue
        if not t.boundingBox.intersects(b.boundingBox):
            continue
        key = id(b)
        if key not in cache:
            cache[key] = tbm.copy(b)
        u = tbm.copy(t)
        try:
            tbm.booleanOperation(u, cache[key], INT)
        except Exception:
            continue
        if u.volume * 1000 > 0.5:
            out.append('%s/%s %.0fmm3' % (cname[:30], b.name[:30], u.volume * 1000))
    return out


def floor_ok(x, y):
    c = cyl(x, y, 0.5, 4.5, 7.0)
    v = c.volume
    u = tbm.copy(c)
    try:
        tbm.booleanOperation(u, tbm.copy(floor), INT)
    except Exception:
        return False
    return u.volume >= 0.98 * v


def env_rect(cx, cy, along_x):
    hx, hy = (ENV_L / 2, ENV_W / 2) if along_x else (ENV_W / 2, ENV_L / 2)
    return (cx - hx, cy - hy, cx + hx, cy + hy)


def dist_to_ir(r, p):
    dx = max(r[0] - p[0], 0, p[0] - r[2])
    dy = max(r[1] - p[1], 0, p[1] - r[3])
    return math.hypot(dx, dy)


t0 = time.time()
for side in ('LEFT', 'RIGHT'):
    xa, xb = REGION[side]
    cands = []
    x = xa
    while x <= xb:
        y = Y_RANGE[0]
        while y <= Y_RANGE[1]:
            for ax in (True, False):
                r = env_rect(x, y, ax)
                if r[0] < 25.0 or r[2] > 225.0 or r[1] < 0.0 or r[3] > 200.0:
                    continue
                cands.append((dist_to_ir(r, IR[side]), x, y, ax, r))
            y += STEP
        x += STEP
    cands.sort(key=lambda c: c[0])
    print('==== %s: %d ตำแหน่งที่จะลอง (เรียงจากใกล้ IR %s)' % (side, len(cands), IR[side]))
    found = 0
    tried = 0
    for (d, x, y, ax, r) in cands:
        if time.time() - t0 > T_LIMIT:
            print('[หมดเวลา %.0f s]' % T_LIMIT)
            break
        tried += 1
        t = box(r[0], r[1], Z0, r[2], r[3], Z1)
        h = hits(t, ('solid',))
        if h:
            continue
        if not floor_ok(x, y):
            continue
        w = hits(t, ('wire', 'ir'))
        found += 1
        print('ว่าง #%d ศูนย์ (%.1f, %.1f) แกนยาว %s  กรอบ x %.1f–%.1f y %.1f–%.1f  ห่าง IR %.1f mm  ชนสายเดิม: %s'
              % (found, x, y, 'x' if ax else 'y', r[0], r[2], r[1], r[3], d, w if w else 'ไม่มี'))
        if found >= 6:
            break
    print('ลองไป %d ตำแหน่ง, พบ %d' % (tried, found))
print('เวลา %.0f s' % (time.time() - t0))

vp = app.activeViewport
try:
    cam = vp.camera
    cam.viewOrientation = adsk.core.ViewOrientations.TopViewOrientation
    cam.isFitView = True
    vp.camera = cam
    vp.refresh()
    adsk.doEvents()
    vp.saveAsImageFile(RESULT_PREFIX + '_top.png', 1600, 1000)
    print('ภาพ top')
except Exception:
    print('[image failed]\n' + traceback.format_exc())
