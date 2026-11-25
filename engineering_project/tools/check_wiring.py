# -*- coding: utf-8 -*-
"""ตรวจเส้นทางสายในคลาวด์ ก่อนวาดลง Fusion (2026-11-25)
ใช้ mesh จาก job 130 (cad/bridge/results/130_meshes) + เส้นทางจาก cad/wiring/wiring_v2.py
รายงาน: สายเส้นไหน ลอด body ไหน ที่จุดใด (ไม่นับช่วง 5 mm ที่ปลายสาย = ที่เสียบขั้ว)
วิธี: จุดบนแกนสายทุก 2 mm + วงรอบผิวท่อ 8 จุด (รัศมี d/2) → หาว่าจุดอยู่ในเนื้อ body (signed distance > 0.2 mm)
ใช้:  python3 check_wiring.py [ชื่อโมดูลสาย=wiring_v2]
"""
import os, sys, struct, math
import numpy as np
import trimesh

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
MESH = os.path.join(REPO, 'cad', 'bridge', 'results', '130_meshes')
sys.path.insert(0, os.path.join(REPO, 'cad', 'wiring'))
mod = __import__(sys.argv[1] if len(sys.argv) > 1 else 'wiring_v2')

# body ที่สายจะทะลุได้โดยตั้งใจ (ช่องร้อยสาย/ขั้วปลายทาง ตรวจด้วยตาแทน) — ว่างไว้ก่อน
IGNORE_BODY = ()


def load():
    out = []
    for line in open(os.path.join(MESH, 'index.txt'), encoding='utf-8'):
        if not line.strip():
            continue
        i, path, comp, body, vis, nv, nt = line.rstrip('\n').split('|')
        nv, nt = int(nv), int(nt)
        raw = open(os.path.join(MESH, '%04d.bin' % int(i)), 'rb').read()
        v = np.frombuffer(raw[:12 * nv], dtype='<f4').reshape(-1, 3).astype(float)
        f = np.frombuffer(raw[12 * nv:], dtype='<i4').reshape(-1, 3)
        m = trimesh.Trimesh(v, f[:, ::-1], process=True)  # กลับลำดับจุด เพราะพลิกแกน y ทำให้ผิวกลับด้าน
        if m.volume < 0:
            m.invert()
        out.append(dict(name='%s / %s' % (comp, body), vis=int(vis), m=m, lo=m.bounds[0], hi=m.bounds[1]))
    return out


def samples(path, d, skip=5.0):
    pts, seg = [], []
    L = [0.0]
    for a, b in zip(path[:-1], path[1:]):
        L.append(L[-1] + math.dist(a, b))
    tot = L[-1]
    for k, (a, b) in enumerate(zip(path[:-1], path[1:])):
        a, b = np.array(a, float), np.array(b, float)
        l = np.linalg.norm(b - a)
        if l < 1e-6:
            continue
        t = (b - a) / l
        u = np.cross(t, [0, 0, 1]) if abs(t[2]) < 0.9 else np.cross(t, [1, 0, 0])
        u /= np.linalg.norm(u)
        w = np.cross(t, u)
        for s in np.arange(0, l + 1e-6, 2.0):
            pos = L[k] + s
            if pos < skip or pos > tot - skip:
                continue
            c = a + t * s
            pts.append(c)
            seg.append(k)
            for ang in np.linspace(0, 2 * math.pi, 8, endpoint=False):
                pts.append(c + (u * math.cos(ang) + w * math.sin(ang)) * d / 2)
                seg.append(k)
    return np.array(pts), seg


def main():
    bodies = load()
    print('body %d ตัว' % len(bodies))
    bad = 0
    for c in mod.C:
        P, seg = samples(c['path'], c['d'])
        if len(P) == 0:
            continue
        hits = {}
        for b in bodies:
            if any(k in b['name'] for k in IGNORE_BODY):
                continue
            sel = np.all((P >= b['lo'] - 0.5) & (P <= b['hi'] + 0.5), axis=1)
            if not sel.any():
                continue
            sd = trimesh.proximity.signed_distance(b['m'], P[sel])
            ins = sd > 0.2
            if ins.any():
                q = P[sel][ins]
                hits[b['name']] = (len(q), q.mean(axis=0), sd[ins].max())
        if hits:
            bad += 1
            print('%-4s %s' % (c['id'], c['name']))
            for n, (k, p, dep) in sorted(hits.items(), key=lambda x: -x[1][0]):
                print('     ชน %-70s %3d จุด ลึก %.1f mm ราว (%.0f, %.0f, %.0f)' % (n[:70], k, dep, *p))
    for dm in getattr(mod, 'NEW_DUMMIES', []):
        P = np.array([[x, y, z] for x in np.linspace(dm[1] + .5, dm[4] - .5, 8) for y in np.linspace(dm[2] + .5, dm[5] - .5, 8)
                      for z in np.linspace(dm[3] + .3, dm[6] - .3, 4)])
        for b in bodies:
            sel = np.all((P >= b['lo']) & (P <= b['hi']), axis=1)
            if sel.any():
                sd = trimesh.proximity.signed_distance(b['m'], P[sel])
                if (sd > 0.2).any():
                    bad += 1
                    print('ชิ้นใหม่ %s ชน %s' % (dm[0][:40], b['name']))
    print('สรุป: มีปัญหา %d รายการ' % bad)


if __name__ == '__main__':
    main()
