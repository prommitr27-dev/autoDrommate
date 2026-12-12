# งาน 235 (2026-12-12) อ่านอย่างเดียว ไม่แก้ ไม่ save: แผนที่พื้น Floor_A + ที่ว่างเหนือพื้น หาที่ยึดบอร์ด TCRT จริง
# เหตุ: 234 พบว่าใต้ตำแหน่งจากงาน 230 ไม่มีเนื้อ Floor_A เลย (ช่องเปิด) → 230 เจอ "ที่ว่าง" เพราะเป็นรูพื้น
# ทำ: (1) ตาราง 2 mm หา z ผิวบน Floor_A ทุกจุด (สุ่ม z −2..15 ทีละ 0.5) → พิมพ์แผนที่ ASCII (. = ไม่มีพื้น, ตัวเลข = ผิวบน z)
#     (2) ที่ว่างเหนือผิวพื้น +0.2 ถึง +17 (เสา 4 + บอร์ดสูง 12 + 1) ด้วยชิ้นอื่นทั้งหมด (ไม่นับสาย/ dummy TCRT)
#     (3) หน้าต่างบอร์ด 36.5 x 15.5 (สองแนว) ที่พื้นเต็มใต้ "จุดรู" (Ø7) + ใต้ "แท่น" ปลายอีกข้าง และว่างเหนือพื้นทั้งกรอบ
#         เรียงจากใกล้ช่อง IR, ยืนยันด้วย boolean จริง
import traceback, time, math
app = adsk.core.Application.get()
design = adsk.fusion.Design.cast(app.activeProduct)
if design is None:
    raise RuntimeError('เอกสารยังโหลดไม่เสร็จ (design = None)')
root = design.rootComponent
tbm = adsk.fusion.TemporaryBRepManager.get()
INT = adsk.fusion.BooleanTypes.IntersectionBooleanType
M = lambda x, y, z: adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)
V = adsk.core.Vector3D.create
PC = adsk.fusion.PointContainment
INS = (PC.PointInsidePointContainment, PC.PointOnPointContainment)
print('version', app.activeDocument.dataFile.versionNumber)
G = 2.0
ENV_L, ENV_W, CLEAR_H = 36.5, 15.5, 17.0
HOLE_IN = 3.0 + 6.6           # ศูนย์รูห่างขอบกรอบ (เผื่อ 3 + 6.6)
IR = {'LEFT': (34.4, 8.0), 'RIGHT': (215.6, 8.0)}
REGION = {'LEFT': (25.0, 125.0), 'RIGHT': (125.0, 225.0)}
YR = (0.0, 140.0)
t0 = time.time()


def box(x0, y0, z0, x1, y1, z1):
    return tbm.createBox(adsk.core.OrientedBoundingBox3D.create(
        M((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), V(1, 0, 0), V(0, 1, 0),
        abs(x1 - x0) / 10.0, abs(y1 - y0) / 10.0, abs(z1 - z0) / 10.0))


def cyl(x, y, z0, z1, d):
    return tbm.createCylinderOrCone(M(x, y, z0), d / 20.0, M(x, y, z1), d / 20.0)


def bb_mm(b):
    bb = b.boundingBox
    return ((bb.minPoint.x * 10, bb.maxPoint.x * 10), (-bb.maxPoint.y * 10, -bb.minPoint.y * 10), (bb.minPoint.z * 10, bb.maxPoint.z * 10))


floor, others = None, []
for o in root.allOccurrences:
    for j in range(o.bRepBodies.count):
        b = o.bRepBodies.item(j)
        if not b.isSolid:
            continue
        if b.name == 'Floor_A':
            floor = b
            continue
        cn = o.component.name
        if cn.startswith('Wiring') or 'TCRT5000' in b.name:
            continue
        others.append((b, bb_mm(b), cn))
print('Floor_A', bb_mm(floor), 'others', len(others))
ZS = [z * 0.5 for z in range(-4, 31)]


def floor_top(x, y):
    top = None
    for z in ZS:
        if floor.pointContainment(M(x, y, z)) in INS:
            top = z
    return top


for side in ('LEFT', 'RIGHT'):
    ts = time.time()
    xa, xb = REGION[side]
    nx, ny = int((xb - xa) / G) + 1, int((YR[1] - YR[0]) / G) + 1
    ft = [[floor_top(xa + i * G, YR[0] + k * G) for k in range(ny)] for i in range(nx)]
    print('==== %s แผนที่ผิวบนพื้น (แถว = y ทีละ 4, คอลัมน์ = x ทีละ 2 จาก %.0f): . ไม่มีพื้น, a=z≤1 b=1–3 c=3–5 d=5–7 e>7' % (side, xa))
    for k in range(0, ny, 2):
        row = ''
        for i in range(nx):
            t = ft[i][k]
            row += '.' if t is None else ('a' if t <= 1 else 'b' if t <= 3 else 'c' if t <= 5 else 'd' if t <= 7 else 'e')
        print('y%5.0f %s' % (YR[0] + k * G, row))
    near = [(b, bb) for (b, bb, cn) in others if bb[0][1] > xa and bb[0][0] < xb and bb[1][1] > YR[0] and bb[1][0] < YR[1] and bb[2][0] < 30]
    occ = [[False] * ny for _ in range(nx)]
    for i in range(nx):
        x = xa + i * G
        for k in range(ny):
            y = YR[0] + k * G
            t = ft[i][k]
            if t is None:
                continue
            zs = [t + 0.5, t + 4.0, t + 8.0, t + 12.0, t + 16.5]
            for (b, bb) in near:
                if not (bb[0][0] - 0.1 <= x <= bb[0][1] + 0.1 and bb[1][0] - 0.1 <= y <= bb[1][1] + 0.1):
                    continue
                if any(bb[2][0] <= z <= bb[2][1] and b.pointContainment(M(x, y, z)) in INS for z in zs):
                    occ[i][k] = True
                    break
    print('แผนที่ %.0f s' % (time.time() - ts))
    cands = []
    for ax in (True, False):
        L, W = (ENV_L, ENV_W) if ax else (ENV_W, ENV_L)
        ci, ck = int(math.ceil(L / G)) + 1, int(math.ceil(W / G)) + 1
        for i in range(0, nx - ci + 1):
            for k in range(0, ny - ck + 1):
                cells = [(i + a, k + c) for a in range(ci) for c in range(ck)]
                if any(occ[a][c] for a, c in cells):
                    continue
                tops = [ft[a][c] for a, c in cells if ft[a][c] is not None]
                if not tops:
                    continue
                cx, cy = xa + (i + (ci - 1) / 2.0) * G, YR[0] + (k + (ck - 1) / 2.0) * G
                p = IR[side]
                for sgn in (+1, -1):     # ปลายรูอยู่ฝั่ง + หรือ − ของแกนยาว
                    hx, hy = (cx + sgn * (L / 2 - HOLE_IN), cy) if ax else (cx, cy + sgn * (W / 2 - HOLE_IN))
                    px, py = (cx - sgn * (L / 2 - 6.0), cy) if ax else (cx, cy - sgn * (W / 2 - 6.0))
                    hs = [ft[int(round((hx + dx - xa) / G))][int(round((hy + dy - YR[0]) / G))] for dx in (-2, 0, 2) for dy in (-2, 0, 2)
                          if 0 <= int(round((hx + dx - xa) / G)) < nx and 0 <= int(round((hy + dy - YR[0]) / G)) < ny]
                    ps = [ft[int(round((px + dx - xa) / G))][int(round((py + dy - YR[0]) / G))] for dx in (-2, 0, 2) for dy in (-4, 0, 4)
                          if 0 <= int(round((px + dx - xa) / G)) < nx and 0 <= int(round((py + dy - YR[0]) / G)) < ny]
                    if len(hs) < 9 or any(t is None for t in hs) or len(ps) < 9 or any(t is None for t in ps):
                        continue
                    if max(hs) - min(hs) > 0.6 or max(ps) - min(ps) > 0.6:
                        continue
                    d = math.hypot(cx - p[0], cy - p[1])
                    cands.append((d, cx, cy, ax, sgn, (hx, hy), max(hs)))
    cands.sort(key=lambda c: c[0])
    print('หน้าต่างผ่านจากแผนที่ %d' % len(cands))
    shown, seen = 0, []
    for (d, cx, cy, ax, sgn, hp, ztop) in cands:
        if shown >= 6 or time.time() - t0 > 540:
            break
        if any(abs(cx - a) < 6 and abs(cy - b) < 6 for a, b in seen):
            continue
        seen.append((cx, cy))
        L, W = (ENV_L, ENV_W) if ax else (ENV_W, ENV_L)
        t = box(cx - L / 2, cy - W / 2, ztop + 0.3, cx + L / 2, cy + W / 2, ztop + CLEAR_H)
        hit = []
        for (b, bb) in near:
            if not t.boundingBox.intersects(b.boundingBox):
                continue
            u = tbm.copy(t)
            try:
                tbm.booleanOperation(u, tbm.copy(b), INT)
            except Exception:
                continue
            if u.volume * 1000 > 0.5:
                hit.append('%s %.0fmm3' % (b.name[:30], u.volume * 1000))
        fl = tbm.copy(cyl(hp[0], hp[1], ztop - 4.0, ztop - 0.3, 7.0))
        tbm.booleanOperation(fl, tbm.copy(floor), INT)
        print('%s ศูนย์ (%.1f, %.1f) แกนยาว %s รู (%.1f, %.1f) ผิวพื้น z %.1f ห่าง IR %.0f | ชน: %s | เนื้อใต้รู Ø7 ลึก 3.7: %.0f mm3 (เต็ม 142)'
              % (side, cx, cy, 'x' if ax else 'y', hp[0], hp[1], ztop, d, hit if hit else 'ไม่มี', fl.volume * 1000))
        if not hit:
            shown += 1
print('เวลารวม %.0f s' % (time.time() - t0))
