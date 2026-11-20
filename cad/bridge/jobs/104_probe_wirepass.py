# งาน 104 (2026-11-20) อ่านอย่างเดียว ไม่แก้แบบ ไม่ save:
# หาที่เจาะช่องร้อยสายผ่านชั้นบน (ตอนนี้ชั้นบนไม่มีช่องเลย สายจากชั้นล่างขึ้นมาไม่ได้)
# สำหรับแต่ละช่องที่เสนอ: วัดว่ามี body อะไรทับในโซน "บนชั้น" (z 49-80) "ในชั้น" (z 45-49) "ใต้ชั้น" (z 10-45)
# ขยายขอบช่องออก 3 mm เพื่อดูของที่ชิดเกินไปด้วย
import traceback
app = adsk.core.Application.get()
design = adsk.fusion.Design.cast(app.activeProduct)
root = design.rootComponent
tbm = adsk.fusion.TemporaryBRepManager.get()
INTER = adsk.fusion.BooleanTypes.IntersectionBooleanType
CAND = {
    'W1 กลาง (MDD3A/encoder/IMU)': (112, 98, 138, 112),
    'W2 ท้ายขวา (สายแบต)': (140, 229, 170, 239),
    'W3 หน้าขวา (ToF/N20/ESP32)': (190, 86, 208, 98),
    'W1b กลางทางเลือก': (112, 60, 138, 74),
    'W2b ท้ายกลางทางเลือก': (120, 150, 150, 160),
}
ZONES = {'บนชั้น z49-80': (49, 80), 'ในชั้น z45-49': (45, 49), 'ใต้ชั้น z10-45': (10, 45)}
M = 3.0

def box(x0, y0, z0, x1, y1, z1):
    c = adsk.core.Point3D.create((x0 + x1) / 20.0, -(y0 + y1) / 20.0, (z0 + z1) / 20.0)
    ob = adsk.core.OrientedBoundingBox3D.create(c, adsk.core.Vector3D.create(1, 0, 0), adsk.core.Vector3D.create(0, 1, 0),
                                                (x1 - x0) / 10.0, (y1 - y0) / 10.0, (z1 - z0) / 10.0)
    return tbm.createBox(ob)

bodies = []
for occ in root.allOccurrences:
    if not occ.isLightBulbOn:
        continue
    for i in range(occ.bRepBodies.count):
        b = occ.bRepBodies.item(i)
        if b.isSolid and b.isLightBulbOn:
            bodies.append((occ.component.name + '/' + b.name, b))
print('bodies', len(bodies))
# sanity: กรอบของ Deck_Front ในพิกัดหุ่น
for n, b in bodies:
    if n.startswith('Deck_Front') or n.startswith('Deck_Rear'):
        bb = tbm.copy(b).boundingBox
        print('  %s copy bbox x %.1f-%.1f y %.1f-%.1f z %.1f-%.1f' % (n, bb.minPoint.x * 10, bb.maxPoint.x * 10, -bb.maxPoint.y * 10, -bb.minPoint.y * 10, bb.minPoint.z * 10, bb.maxPoint.z * 10))
for cn, (x0, y0, x1, y1) in CAND.items():
    print('== %s  x %g-%g y %g-%g (ขยาย %g)' % (cn, x0, x1, y0, y1, M))
    for zn, (z0, z1) in ZONES.items():
        full = (x1 - x0 + 2 * M) * (y1 - y0 + 2 * M) * (z1 - z0)
        hits = []
        for n, b in bodies:
            try:
                t = box(x0 - M, y0 - M, z0, x1 + M, y1 + M, z1)
                bc = tbm.copy(b)
                tbm.booleanOperation(t, bc, INTER)
                v = t.volume * 1000.0
                if v > 0.05:
                    hits.append((v, n))
            except Exception:
                pass
        hits.sort(reverse=True)
        print('  %s (โซนเต็ม %.0f mm3): ' % (zn, full) + ('; '.join('%s %.0f' % (n, v) for v, n in hits) if hits else 'ว่าง'))
