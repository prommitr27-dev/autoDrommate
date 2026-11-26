# งาน 140 (2026-11-26): อ่านอย่างเดียว — ดึง mesh ทุก body ใหม่หลังงาน 139 (มุมโค้ง R15) ทับ results/130_meshes ให้สคริปต์ตรวจชนในคลาวด์ใช้ (สำเนาของงาน 130)
# ดึง mesh หยาบของทุก body (ยกเว้นสาย "Wiring v1") ในพิกัดหุ่น mm ไปไว้ที่ cad/bridge/results/130_meshes/
# ใช้ตรวจในคลาวด์ว่าเส้นทางสาย v2 ไม่ลอดฝา/ซุ้มล้อ/บอร์ด ก่อนวาดลงแบบจริง
# รูปแบบไฟล์: index.txt (บรรทัดละ: idx|path|component|body|visible|nverts|ntris) และ NNNN.bin = float32 xyz * nverts + int32 * 3*ntris
import os, struct, traceback
app = adsk.core.Application.get()
design = adsk.fusion.Design.cast(app.activeProduct)
root = design.rootComponent
out = RESULT_PREFIX.replace('140_mesh_dump_after_r15', '130_meshes')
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
