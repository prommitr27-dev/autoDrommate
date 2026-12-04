# งาน 228 (2026-12-04) อ่านอย่างเดียว ไม่แก้แบบ ไม่ save: ตรวจตะกร้าน็อต/เสา Shopee เทียบแบบ
# A) รายการ body ตัวยึด dummy ทุกตัว (bolt/screw/nut/insert/standoff/washer/thumb) + กรอบ
# B) สแกนรูในชิ้นพิมพ์: ผิวทรงกระบอกเว้า Ø2.2–7.2 และกรวย (เคาเตอร์ซิงก์) จัดกลุ่มตามแกน
#    แต่ละกลุ่ม: รูในแต่ละ body (Ø, ช่วงตามแกน), กรวย, เนื้อวัสดุตามแนวแกนที่รัศมี 2.3 (= ที่หัวสกรู/น็อตนั่ง)
#    และ dummy ตัวยึดที่อยู่บนแกน
# C) body ที่เกี่ยวกับ N20 / แปรง / พัดลม / เสา พร้อมกรอบ
import traceback, time, math
app = adsk.core.Application.get()
design = adsk.fusion.Design.cast(app.activeProduct)
root = design.rootComponent
tbm = adsk.fusion.TemporaryBRepManager.get()
INT = adsk.fusion.BooleanTypes.IntersectionBooleanType
t0 = time.time()
T_LIMIT = 540.0

print('doc', app.activeDocument.name, 'version', app.activeDocument.dataFile.versionNumber)

FAST_KW = ('bolt', 'screw', 'nut', 'insert', 'heat-set', 'washer', 'standoff', 'thumb', 'spacer', 'dowel', 'pin ')
SKIP_COMP = ('Wiring', 'vendor', 'mg996', 'Motor_25GA', 'Pololu', 'Raspberry', 'Brio', 'PCA9685', 'Old PanTilt',
             'Multi Purpose', 'KCD4', 'Caster ball', 'LiPo')


def mm(p):
    return (p.x * 10.0, -p.y * 10.0, p.z * 10.0)


def bb(b):
    a, c = mm(b.boundingBox.minPoint), mm(b.boundingBox.maxPoint)
    return (a[0], min(a[1], c[1]), a[2], c[0], max(a[1], c[1]), c[2])


def is_fast(name):
    n = name.lower()
    return any(k in n for k in FAST_KW)


def ascii_ok(s):
    return all(ord(ch) < 128 for ch in s)


allb = []
for o in root.allOccurrences:
    cname = o.component.name
    for j in range(o.bRepBodies.count):
        b = o.bRepBodies.item(j)
        if b.isSolid and b.isVisible:
            allb.append((b, cname))
for j in range(root.bRepBodies.count):
    b = root.bRepBodies.item(j)
    if b.isSolid and b.isVisible:
        allb.append((b, 'root'))
print('bodies (visible solid)', len(allb))

# ---------- A
print('\n==== A. ตัวยึด dummy')
fast = []
for (b, c) in allb:
    if is_fast(b.name) or (is_fast(c) and 'dummy' in c.lower() and ('M3' in b.name or 'M2' in b.name)):
        x0, y0, z0, x1, y1, z1 = bb(b)
        fast.append((b, c))
        print('F | %s / %s | x %.1f–%.1f y %.1f–%.1f z %.1f–%.1f | %.0f mm3' % (c[:40], b.name[:90], x0, x1, y0, y1, z0, z1, b.volume * 1000))
print('รวม dummy ตัวยึด', len(fast))
fast_ids = set(id(b) for (b, c) in fast)

# ---------- C
print('\n==== C. N20 / แปรง / พัดลม / เสา')
for (b, c) in allb:
    s = (c + ' ' + b.name).lower()
    if any(k in s for k in ('n20', 'brush', 'fan', 'standoff', 'coupl', 'roller', 'tray', 'debris')):
        x0, y0, z0, x1, y1, z1 = bb(b)
        print('C | %s / %s | x %.1f–%.1f y %.1f–%.1f z %.1f–%.1f' % (c[:45], b.name[:70], x0, x1, y0, y1, z0, z1))

# ---------- B
print('\n==== B. รูในชิ้นพิมพ์')
printed = []
for (b, c) in allb:
    if id(b) in fast_ids:
        continue
    if any(k.lower() in c.lower() for k in SKIP_COMP) or 'dummy' in c.lower() or not ascii_ok(c):
        continue
    printed.append((b, c))
print('ชิ้นที่สแกน', len(printed), ':', ', '.join(sorted(set(b.name for (b, c) in printed))))

holes = []   # (axis(unit tuple), point(mm), kind, dia, t0, t1, bodyname)


def unit(v):
    l = math.sqrt(v[0] ** 2 + v[1] ** 2 + v[2] ** 2)
    v = (v[0] / l, v[1] / l, v[2] / l)
    i = max(range(3), key=lambda k: abs(v[k]))
    if v[i] < 0:
        v = (-v[0], -v[1], -v[2])
    return v


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


for (b, c) in printed:
    for f in b.faces:
        g = f.geometry
        try:
            if isinstance(g, adsk.core.Cylinder):
                d = g.radius * 20.0
                if d < 2.2 or d > 7.2:
                    continue
                ok, pt = f.evaluator.getPointAtParameter(adsk.core.Point2D.create(
                    (f.evaluator.parametricRange().minPoint.x + f.evaluator.parametricRange().maxPoint.x) / 2,
                    (f.evaluator.parametricRange().minPoint.y + f.evaluator.parametricRange().maxPoint.y) / 2))
                ok, n = f.evaluator.getNormalAtPoint(pt)
                o = g.origin
                ax = g.axis
                ax.normalize()
                w = adsk.core.Vector3D.create(pt.x - o.x, pt.y - o.y, pt.z - o.z)
                along = w.dotProduct(ax)
                radial = adsk.core.Vector3D.create(w.x - ax.x * along, w.y - ax.y * along, w.z - ax.z * along)
                if radial.dotProduct(n) > 0:     # normal away from axis = boss, not hole
                    continue
                kind = 'cyl'
            elif isinstance(g, adsk.core.Cone):
                d = g.radius * 20.0
                o = g.origin
                ax = g.axis
                ax.normalize()
                kind = 'cone%.0f' % math.degrees(g.halfAngle)
            else:
                continue
        except Exception:
            continue
        A = unit((ax.x, -ax.y, ax.z))
        P = mm(o)
        # face extent along axis
        bx = f.boundingBox
        ts = []
        for xx in (bx.minPoint.x, bx.maxPoint.x):
            for yy in (bx.minPoint.y, bx.maxPoint.y):
                for zz in (bx.minPoint.z, bx.maxPoint.z):
                    ts.append(dot(mm(adsk.core.Point3D.create(xx, yy, zz)), A))
        if kind.startswith('cone'):
            # radius at both ends of the face from bbox perpendicular size is unreliable; report face extent
            pass
        holes.append((A, P, kind, d, min(ts), max(ts), b.name, c))

print('หน้ารู/กรวย', len(holes))

# cluster by axis line
clusters = []
for h in holes:
    A, P = h[0], h[1]
    q = (P[0] - A[0] * dot(P, A), P[1] - A[1] * dot(P, A), P[2] - A[2] * dot(P, A))
    placed = False
    for cl in clusters:
        if dot(cl['A'], A) > 0.995:
            d2 = sum((cl['q'][k] - q[k]) ** 2 for k in range(3))
            if d2 < 0.8 ** 2:
                cl['h'].append(h)
                placed = True
                break
    if not placed:
        clusters.append({'A': A, 'q': q, 'h': [h]})
print('แกนรู', len(clusters))

# candidate bodies for stack: everything visible except fastener dummies and wiring
stackb = [(b, c) for (b, c) in allb if id(b) not in fast_ids and not c.startswith('Wiring')]
cache = {}


def segs(A, q, u, tmin, tmax):
    p0 = (q[0] + A[0] * tmin + u[0] * 2.3, q[1] + A[1] * tmin + u[1] * 2.3, q[2] + A[2] * tmin + u[2] * 2.3)
    p1 = (q[0] + A[0] * tmax + u[0] * 2.3, q[1] + A[1] * tmax + u[1] * 2.3, q[2] + A[2] * tmax + u[2] * 2.3)
    P0 = adsk.core.Point3D.create(p0[0] / 10, -p0[1] / 10, p0[2] / 10)
    P1 = adsk.core.Point3D.create(p1[0] / 10, -p1[1] / 10, p1[2] / 10)
    t = tbm.createCylinderOrCone(P0, 0.02, P1, 0.02)
    out = []
    for (b, c) in stackb:
        if not t.boundingBox.intersects(b.boundingBox):
            continue
        k = id(b)
        if k not in cache:
            cache[k] = tbm.copy(b)
        x = tbm.copy(t)
        try:
            tbm.booleanOperation(x, cache[k], INT)
        except Exception:
            continue
        if x.volume <= 1e-7:
            continue
        for lump in x.lumps:
            lb = lump.boundingBox
            ts = [dot(mm(lb.minPoint), A), dot(mm(lb.maxPoint), A)]
            out.append((min(ts), max(ts), b.name))
    out.sort()
    return out


def perp(A):
    r = (0, 0, 1) if abs(A[2]) < 0.9 else (1, 0, 0)
    u = (A[1] * r[2] - A[2] * r[1], A[2] * r[0] - A[0] * r[2], A[0] * r[1] - A[1] * r[0])
    l = math.sqrt(dot(u, u))
    return (u[0] / l, u[1] / l, u[2] / l)


# fastener dummies on axis
fbb = [(b, c, bb(b)) for (b, c) in fast]

clusters.sort(key=lambda cl: (round(cl['A'][2]), cl['q']))
for i, cl in enumerate(clusters):
    if time.time() - t0 > T_LIMIT:
        print('[หมดเวลา] เหลือ', len(clusters) - i, 'แกน')
        break
    A, q = cl['A'], cl['q']
    tmin = min(h[4] for h in cl['h']) - 12
    tmax = max(h[5] for h in cl['h']) + 12
    ax = 'z' if abs(A[2]) > 0.99 else ('x' if abs(A[0]) > 0.99 else ('y' if abs(A[1]) > 0.99 else '(%.2f,%.2f,%.2f)' % A))
    print('\n-- แกน %d %s ผ่าน (%.1f, %.1f, %.1f)' % (i, ax, q[0], q[1], q[2]))
    for h in sorted(cl['h'], key=lambda h: h[4]):
        print('   %s Ø%.2f t %.1f–%.1f  %s' % (h[2], h[3], h[4], h[5], h[6]))
    u = perp(A)
    for sgn in (1, -1):
        uu = (u[0] * sgn, u[1] * sgn, u[2] * sgn)
        s = segs(A, q, uu, tmin, tmax)
        print('   เนื้อที่ r2.3 %s: %s' % ('+' if sgn > 0 else '-', '; '.join('%.1f–%.1f %s' % (a, b_, n[:22]) for (a, b_, n) in s)))
    on = []
    for (b, c, r) in fbb:
        # axis point at some t inside bbox (with 0.5 tolerance)
        for tt in range(int(tmin), int(tmax) + 1):
            p = (q[0] + A[0] * tt, q[1] + A[1] * tt, q[2] + A[2] * tt)
            if r[0] - 0.5 <= p[0] <= r[3] + 0.5 and r[1] - 0.5 <= p[1] <= r[4] + 0.5 and r[2] - 0.5 <= p[2] <= r[5] + 0.5:
                on.append(b.name[:70])
                break
    print('   dummy บนแกน:', ' | '.join(on) if on else 'ไม่มี')
print('\nเวลา %.0f s' % (time.time() - t0))
