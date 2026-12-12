# งาน 230 (2026-12-12) อ่านอย่างเดียว ไม่แก้แบบ ไม่ save — แทน 227 ที่หมดเวลา (420 s, ลองได้ 314 ตำแหน่ง, ไม่เจอ)
# หาที่ว่างบน Floor_A วางบอร์ดโมดูล TCRT5000 2 แผ่น (ซ้าย/ขวา) ใกล้ช่อง IR มุมหน้า (34.4, 8.0) / (215.6, 8.0)
# บอร์ดจริง 30.5 x 13.5 สูง 12 [จริง Joo 2026-12-12] → กรอบที่หา 36.5 x 15.5 (เผื่อขา/สายปลายละ 3, ข้างละ 1) z 5.2–21.2
# วิธีเร็ว: (1) สุ่มจุด pointContainment ตาราง 2 mm x 4 ระดับ z → แผนที่ช่องว่าง 2D
#           (2) หาหน้าต่างว่างขนาดกรอบ (สองแนว) เรียงจากใกล้ IR
#           (3) ยืนยันตัวที่ดีที่สุดด้วย boolean จริง + พื้นใต้จุดกลางเต็ม (ไว้เจาะ M3)
# ไม่นับ: สาย Wiring* (รายงานแยก), dummy TCRT5000, Floor_A เอง
import traceback, time, math
app = adsk.core.Application.get()
design = adsk.fusion.Design.cast(app.activeProduct)
if design is None:
    raise RuntimeError('เอกสารยังโหลดไม่เสร็จ (design = None) — เปิด autoDrommate chassis v1 แล้วรันใหม่')
root = design.rootComponent
tbm = adsk.fusion.TemporaryBRepManager.get()
INT = adsk.fusion.BooleanTypes.IntersectionBooleanType
M = lambda x, y, z: adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)
V = adsk.core.Vector3D.create
INSIDE = adsk.fusion.PointContainment.PointInsidePointContainment
ONPT = adsk.fusion.PointContainment.PointOnPointContainment

print('version', app.activeDocument.dataFile.versionNumber)
ENV_L, ENV_W, Z0, Z1 = 36.5, 15.5, 5.2, 21.2
ZS = (6.0, 10.0, 14.0, 18.0, 21.0)
IR = {'LEFT': (34.4, 8.0), 'RIGHT': (215.6, 8.0)}
REGION = {'LEFT': (25.0, 125.0), 'RIGHT': (125.0, 225.0)}
Y_RANGE = (0.0, 160.0)
G = 2.0
T_LIMIT = 540.0
t0 = time.time()


def box(x0, y0, z0, x1, y1, z1):
    return tbm.createBox(adsk.core.OrientedBoundingBox3D.create(
        M((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), V(1, 0, 0), V(0, 1, 0),
        abs(x1 - x0) / 10.0, abs(y1 - y0) / 10.0, abs(z1 - z0) / 10.0))


def cyl(x, y, z0, z1, d):
    return tbm.createCylinderOrCone(M(x, y, z0), d / 20.0, M(x, y, z1), d / 20.0)


def bb_mm(b):
    bb = b.boundingBox
    xs = (bb.minPoint.x * 10, bb.maxPoint.x * 10)
    ys = (-bb.maxPoint.y * 10, -bb.minPoint.y * 10)
    zs = (bb.minPoint.z * 10, bb.maxPoint.z * 10)
    return xs, ys, zs


bodies, floor = [], None
for o in root.allOccurrences:
    for j in range(o.bRepBodies.count):
        b = o.bRepBodies.item(j)
        if not b.isSolid:
            continue
        if b.name == 'Floor_A':
            floor = b
            continue
        cname = o.component.name
        kind = 'wire' if cname.startswith('Wiring') else ('ir' if 'TCRT5000' in b.name else 'solid')
        bodies.append((b, kind, cname, bb_mm(b)))
for j in range(root.bRepBodies.count):
    b = root.bRepBodies.item(j)
    if b.isSolid:
        bodies.append((b, 'solid', 'root', bb_mm(b)))
print('bodies', len(bodies), 'Floor_A', 'พบ' if floor else 'ไม่พบ')
cache = {}


def hits(t, kinds):
    out = []
    for (b, kind, cname, _) in bodies:
        if kind not in kinds:
            continue
        if not t.boundingBox.intersects(b.boundingBox):
            continue
        k = id(b)
        if k not in cache:
            cache[k] = tbm.copy(b)
        u = tbm.copy(t)
        try:
            tbm.booleanOperation(u, cache[k], INT)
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


for side in ('LEFT', 'RIGHT'):
    ts = time.time()
    xa, xb = REGION[side]
    ya, yb = Y_RANGE
    nx, ny = int((xb - xa) / G) + 1, int((yb - ya) / G) + 1
    # ตัวที่อยู่ในชั้น z และพื้นที่ฝั่งนี้
    near = [(b, bb) for (b, kind, c, bb) in bodies if kind == 'solid'
            and bb[2][1] > Z0 and bb[2][0] < Z1 and bb[0][1] > xa and bb[0][0] < xb and bb[1][1] > ya and bb[1][0] < yb]
    occ = [[False] * ny for _ in range(nx)]
    npts = 0
    for i in range(nx):
        x = xa + i * G
        for k in range(ny):
            y = ya + k * G
            for (b, bb) in near:
                if not (bb[0][0] - 0.1 <= x <= bb[0][1] + 0.1 and bb[1][0] - 0.1 <= y <= bb[1][1] + 0.1):
                    continue
                hit = False
                for z in ZS:
                    if bb[2][0] <= z <= bb[2][1]:
                        npts += 1
                        if b.pointContainment(M(x, y, z)) in (INSIDE, ONPT):
                            hit = True
                            break
                if hit:
                    occ[i][k] = True
                    break
        if time.time() - t0 > T_LIMIT:
            print('[หมดเวลาตอนทำแผนที่]')
            break
    print('==== %s: ตัวในชั้น %d, จุดทดสอบ %d, แผนที่ %.0f s' % (side, len(near), npts, time.time() - ts))
    # หน้าต่างว่าง: กรอบ + ขอบ 1 ช่องรอบ (กันผนังบางที่หลุดตาราง) ต้องว่างหมด
    cands = []
    for ax in (True, False):
        L, W = (ENV_L, ENV_W) if ax else (ENV_W, ENV_L)
        ci, ck = int(math.ceil(L / G)) + 2, int(math.ceil(W / G)) + 2
        for i in range(0, nx - ci + 1):
            for k in range(0, ny - ck + 1):
                if any(occ[i + a][k + c] for a in range(ci) for c in range(ck)):
                    continue
                cx, cy = xa + (i + ci / 2.0 - 0.5) * G, ya + (k + ck / 2.0 - 0.5) * G
                r = (cx - L / 2, cy - W / 2, cx + L / 2, cy + W / 2)
                if r[0] < 25.0 or r[2] > 225.0 or r[1] < 0.0:
                    continue
                p = IR[side]
                d = math.hypot(max(r[0] - p[0], 0, p[0] - r[2]), max(r[1] - p[1], 0, p[1] - r[3]))
                cands.append((d, cx, cy, ax, r))
    cands.sort(key=lambda c: c[0])
    print('หน้าต่างว่างจากแผนที่ %d' % len(cands))
    found, tried, seen = 0, 0, []
    for (d, cx, cy, ax, r) in cands:
        if time.time() - t0 > T_LIMIT or found >= 5:
            break
        if any(abs(cx - s[0]) < 8 and abs(cy - s[1]) < 8 for s in seen):
            continue
        tried += 1
        t = box(r[0], r[1], Z0, r[2], r[3], Z1)
        h = hits(t, ('solid',))
        if h:
            seen.append((cx, cy))
            print('  ตก (boolean) (%.1f, %.1f): %s' % (cx, cy, h[:3]))
            continue
        fl = floor_ok(cx, cy)
        w = hits(t, ('wire', 'ir'))
        found += 1
        seen.append((cx, cy))
        print('ว่าง #%d ศูนย์ (%.1f, %.1f) แกนยาว %s  กรอบ x %.1f–%.1f y %.1f–%.1f  ห่าง IR %.1f mm  พื้นใต้กลางเต็ม: %s  ชนสายเดิม: %s'
              % (found, cx, cy, 'x' if ax else 'y', r[0], r[2], r[1], r[3], d, 'ใช่' if fl else 'ไม่ (ย้ายรูยึด)', w if w else 'ไม่มี'))
    print('%s: ยืนยัน %d ตำแหน่ง, ผ่าน %d, เวลา %.0f s' % (side, tried, found, time.time() - ts))
print('เวลารวม %.0f s' % (time.time() - t0))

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
