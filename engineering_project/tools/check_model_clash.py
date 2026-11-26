# ตรวจชนทุกคู่ของ body จาก mesh งาน 130 (ไม่นับสาย Wiring) — 2026-11-26 ใช้: python3 check_model_clash.py
import sys, os, numpy as np, trimesh, itertools, pickle
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
sys.argv=['x','wiring_v2']
import check_wiring as cw
B=[b for b in cw.load() if not b['name'].startswith('Wiring')]
print('bodies',len(B))
for b in B:
    m=b['m']; b['wt']=m.is_watertight
    pts=np.vstack([m.vertices, m.sample(min(3000,max(300,int(m.area/4))))])
    b['pts']=pts
res=[]
for a,b in itertools.permutations(B,2):
    lo=np.maximum(a['lo'],b['lo']); hi=np.minimum(a['hi'],b['hi'])
    if np.any(hi-lo< 0.3): continue
    P=a['pts']; sel=np.all((P>=lo-0.01)&(P<=hi+0.01),axis=1)
    if not sel.any(): continue
    sd=trimesh.proximity.signed_distance(b['m'],P[sel])
    k=sd>0.3
    if k.sum()>=3: res.append((a['name'],b['name'],int(k.sum()),float(sd[k].max()),P[sel][k].mean(0)))
pass
seen=set()
for a,b,n,d,p in sorted(res,key=lambda r:-r[3]):
    key=tuple(sorted((a,b)))
    if key in seen: continue
    seen.add(key)
    print('%5.1fmm %4d  %s  <->  %s  @(%.0f,%.0f,%.0f)'%(d,n,a[:60],b[:60],*p))
print('not watertight:',[b['name'] for b in B if not b['wt']])
