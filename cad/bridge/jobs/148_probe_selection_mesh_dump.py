# งาน 148 (2026-11-26): อ่านอย่างเดียว ไม่แก้แบบ ไม่ save
# 1) บอกชื่อชิ้นที่ Joo เลือกค้างไว้ใน Fusion (Joo ถาม "เสานี้คืออะไร") + ขนาด/ตำแหน่ง (พิกัดหุ่น mm)
# 2) ชิ้นทรงเสา (สูง > 2 เท่าความกว้าง) เหนือพื้นชั้นบน
# 3) ดึง mesh ทุก body ใหม่ทับ results/130_meshes (หลังงาน 146 + ของที่ Joo ใส่เอง) ไว้ตรวจชนในคลาวด์ก่อนแก้ที่ยึด ToF
import os, struct, traceback
app = adsk.core.Application.get()
design = adsk.fusion.Design.cast(app.activeProduct)
root = design.rootComponent
def bbs(bb):
    return 'x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (bb.minPoint.x * 10, bb.maxPoint.x * 10, -bb.maxPoint.y * 10, -bb.minPoint.y * 10, bb.minPoint.z * 10, bb.maxPoint.z * 10)
sel = app.userInterface.activeSelections
print('เลือกอยู่ %d ชิ้น' % sel.count)
for i in range(sel.count):
    e = sel.item(i).entity
    try:
        nm = getattr(e, 'name', '')
        oc = getattr(e, 'assemblyContext', None)
        path = oc.fullPathName if oc else ''
        comp = ''
        try:
            comp = e.parentComponent.name
        except Exception:
            pass
        print('SEL %s | %s | comp %s | path %s | %s' % (e.objectType, nm, comp, path, bbs(e.boundingBox)))
        try:
            print('    volume %.0f mm3' % (e.volume * 1000))
        except Exception:
            pass
    except Exception:
        print('SEL ' + traceback.format_exc().splitlines()[-1])
print('--- ชิ้นทรงเสา z บนสุด > 60')
for occ in root.allOccurrences:
    for i in range(occ.bRepBodies.count):
        b = occ.bRepBodies.item(i)
        bb = b.boundingBox
        dx, dy, dz = [(bb.maxPoint.x - bb.minPoint.x) * 10, (bb.maxPoint.y - bb.minPoint.y) * 10, (bb.maxPoint.z - bb.minPoint.z) * 10]
        if bb.maxPoint.z * 10 > 60 and dz > 2 * max(dx, dy) and max(dx, dy) > 3:
            print('%s / %s | %s' % (occ.component.name, b.name, bbs(bb)))
app = adsk.core.Application.get()
design = adsk.fusion.Design.cast(app.activeProduct)
root = design.rootComponent
out = RESULT_PREFIX.replace('148_probe_selection_mesh_dump', '130_meshes')
os.makedirs(out, exist_ok=True)
Q = adsk.fusion.TriangleMeshQualityOptions.LowQualityTriangleMesh
rows, n, tv, tt = [], 0, 0, 0
for occ in root.allOccurrences:
    if occ.component.name.startswith('Wiring v1'):
        continue
    for i in range(occ.bRepBodies.count):
        b = occ.bRepBodies.item(i)
        try:
            mc = b.meshManager.createMeshCalculator()
            mc.setQuality(Q)
            m = mc.calculate()
            xyz = m.nodeCoordinatesAsDouble
            idx = m.nodeIndices
            nv, nt = len(xyz) // 3, len(idx) // 3
            buf = bytearray()
            for k in range(nv):
                buf += struct.pack('<3f', xyz[3 * k] * 10, -xyz[3 * k + 1] * 10, xyz[3 * k + 2] * 10)
            buf += struct.pack('<%di' % len(idx), *idx)
            with open(os.path.join(out, '%04d.bin' % n), 'wb') as f:
                f.write(buf)
            vis = int(occ.isLightBulbOn and b.isLightBulbOn)
            rows.append('%d|%s|%s|%s|%d|%d|%d' % (n, occ.fullPathName, occ.component.name, b.name, vis, nv, nt))
            n += 1
            tv += nv
            tt += nt
        except Exception:
            print('ERR %s/%s %s' % (occ.fullPathName, b.name, traceback.format_exc().splitlines()[-1]))
with open(os.path.join(out, 'index.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(rows) + '\n')
print('body %d, จุด %d, สามเหลี่ยม %d -> %s' % (n, tv, tt, out))
