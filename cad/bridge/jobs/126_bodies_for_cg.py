# งาน 126 (2026-11-25, หลังยกชั้น + แบต 5200 + เซนเซอร์ AGV) — สำเนาของ 105 อ่านอย่างเดียว ไม่ save: รายชื่อทุก body + ปริมาตร + จุดกึ่งกลางเนื้อ (centroid) + กรอบ ในพิกัดหุ่น (mm)
# ใช้ทำ CG v7 ในคลาวด์: มวลจากตาราง (สเปก/ปริมาตร x ความหนาแน่น) แต่ตำแหน่งจาก Fusion จริง
import traceback
app = adsk.core.Application.get()
design = adsk.fusion.Design.cast(app.activeProduct)
root = design.rootComponent

def linked(o):
    while o is not None:
        try:
            if o.isReferencedComponent:
                return True
        except Exception:
            pass
        o = o.assemblyContext
    return False

print('ROWS: path | component | body | linked | visible | vol_cm3 | cx cy cz (mm, y=จากหน้า) | x0 x1 y0 y1 z0 z1')
n = 0
for occ in root.allOccurrences:
    for i in range(occ.bRepBodies.count):
        b = occ.bRepBodies.item(i)
        try:
            pp = b.physicalProperties
            v = pp.volume
            # centroid = center of mass ของวัสดุเนื้อเดียว: ใช้ getPhysicalProperties ของ body ไม่ขึ้นกับความหนาแน่น
            c = pp.centerOfMass
            bb = b.boundingBox
            print('ROW|%s|%s|%s|%d|%d|%.3f|%.1f|%.1f|%.1f|%.1f|%.1f|%.1f|%.1f|%.1f|%.1f' % (
                occ.fullPathName, occ.component.name, b.name, linked(occ), int(occ.isLightBulbOn and b.isLightBulbOn), v,
                c.x * 10, -c.y * 10, c.z * 10,
                bb.minPoint.x * 10, bb.maxPoint.x * 10, -bb.maxPoint.y * 10, -bb.minPoint.y * 10, bb.minPoint.z * 10, bb.maxPoint.z * 10))
            n += 1
        except Exception:
            print('ERR %s/%s %s' % (occ.fullPathName, b.name, traceback.format_exc().splitlines()[-1]))
print('รวม %d body' % n)
