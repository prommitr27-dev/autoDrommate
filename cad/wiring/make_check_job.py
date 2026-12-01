# -*- coding: utf-8 -*-
"""สร้างงานตรวจเส้นทางสายกับแบบ Fusion ปัจจุบัน (อ่านอย่างเดียว ไม่วาด ไม่ save)
ใช้: python cad/wiring/make_check_job.py 221   → cad/bridge/jobs/221_check_wiring.py
ไม่นับ 6 mm ที่ปลายสาย (ที่เสียบขั้ว) · ไม่ตรวจสายกับสาย"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wiring_v1 as w
n = sys.argv[1]
data = [dict(id=c['id'], path=c['path'], d=c['d']) for c in w.C]
BODY = r'''
app = adsk.core.Application.get()
root = adsk.fusion.Design.cast(app.activeProduct).rootComponent
tbm = adsk.fusion.TemporaryBRepManager.get()
INT = adsk.fusion.BooleanTypes.IntersectionBooleanType
M = lambda p: adsk.core.Point3D.create(p[0] / 10.0, -p[1] / 10.0, p[2] / 10.0)
print('version', app.activeDocument.dataFile.versionNumber)
L = []
for o in root.allOccurrences:
    for j in range(o.bRepBodies.count):
        b = o.bRepBodies.item(j)
        if b.isSolid:
            L.append((o.component.name[:22] + '/' + b.name[:40], b.boundingBox, b))
cache = {}


def trim(path, skip):
    # ตัดปลายสายออก skip mm จากต้น
    out = [list(p) for p in path]
    while len(out) > 1 and skip > 0:
        a, b = out[0], out[1]
        l = math.dist(a, b)
        if l <= skip:
            out.pop(0)
            skip -= l
        else:
            t = skip / l
            out[0] = [a[i] + (b[i] - a[i]) * t for i in range(3)]
            skip = 0
    return out


bad = 0
for c in DATA:
    p = trim(c['path'], 6.0)
    p = trim(p[::-1], 6.0)[::-1]
    hits = {}
    for a, b in zip(p[:-1], p[1:]):
        if math.dist(a, b) < 0.01:
            continue
        t = tbm.createCylinderOrCone(M(a), c['d'] / 20.0, M(b), c['d'] / 20.0)
        for i, (nm, bb, body) in enumerate(L):
            if not t.boundingBox.intersects(bb):
                continue
            if i not in cache:
                cache[i] = tbm.copy(body)
            u = tbm.copy(t)
            try:
                tbm.booleanOperation(u, cache[i], INT)
            except Exception:
                continue
            v = u.volume * 1000
            if v > 0.5:
                k = u.boundingBox
                hits.setdefault(nm, []).append('%.0f mm3 x %.0f..%.0f y %.0f..%.0f z %.0f..%.0f' % (v, k.minPoint.x * 10, k.maxPoint.x * 10, -k.maxPoint.y * 10, -k.minPoint.y * 10, k.minPoint.z * 10, k.maxPoint.z * 10))
    if hits:
        bad += 1
        print('%s:' % c['id'])
        for nm, h in hits.items():
            print('    %s  %s' % (nm, h))
print('สาย %d เส้น ชน %d เส้น' % (len(DATA), bad))
'''
out = os.path.join(HERE, '..', 'bridge', 'jobs', '%s_check_wiring.py' % n)
open(out, 'w', encoding='utf-8', newline='\n').write('# งาน %s อ่านอย่างเดียว: ตรวจเส้นทางสาย (สร้างจาก cad/wiring/make_check_job.py)\nimport json, math\nDATA = json.loads(%r)\n' % (n, json.dumps(data)) + BODY)
print(os.path.normpath(out))
