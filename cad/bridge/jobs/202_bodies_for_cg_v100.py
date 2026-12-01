# งาน 202 (2026-12-01, Fusion v100) — สำเนาของ 126 อ่านอย่างเดียว ไม่ save: รายชื่อทุก body + ปริมาตร + centroid + กรอบ (mm) เพื่อทำ CG v9
# หลังงาน 150–196 (ฝา M3, ครอบล้อ, กันชน, ชั้นบน v5c, XL4015 x2, ล้อประคองจริง)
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
