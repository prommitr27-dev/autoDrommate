# งาน 115 (2026-11-25) อ่านอย่างเดียว ไม่ save: เตรียมยกชั้นบน +5 mm (แบต 3S 5200 140x44x30, Joo เลือกข้อ 2)
# พิมพ์ทุก body พร้อมกรอบ (พิกัดหุ่น mm) + จัดกลุ่ม: ABOVE (z0 >= 44.9 เลื่อนขึ้นทั้งชิ้น) / SPAN (คร่อม z 45 ต้องยืด) / BELOW
# + รายชื่อ body ที่อยู่ในกล่องทางสาย XT60 ที่คิดไว้ (ปลายขวาของแบต): x 198-225, y 185-240, z 15-115
# + ข้อมูล occurrence (ระดับ, transform, linked) ไว้เขียนสคริปต์ยกจริง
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

BOX = (198.0, 225.0, 185.0, 240.0, 15.0, 115.0)
cnt = {'ABOVE': 0, 'SPAN': 0, 'BELOW': 0}
print('ROWS: class|occ path|body|linked|depth|vol_cm3|x0|x1|y0|y1|z0|z1|in_xt60_box')
for occ in root.allOccurrences:
    depth = occ.fullPathName.count('+')
    for i in range(occ.bRepBodies.count):
        b = occ.bRepBodies.item(i)
        try:
            bb = b.boundingBox
            x0, x1 = bb.minPoint.x * 10, bb.maxPoint.x * 10
            y0, y1 = -bb.maxPoint.y * 10, -bb.minPoint.y * 10
            z0, z1 = bb.minPoint.z * 10, bb.maxPoint.z * 10
            cls = 'ABOVE' if z0 >= 44.9 else ('SPAN' if z1 > 45.1 else 'BELOW')
            cnt[cls] += 1
            inbox = int(x1 > BOX[0] and x0 < BOX[1] and y1 > BOX[2] and y0 < BOX[3] and z1 > BOX[4] and z0 < BOX[5])
            print('ROW|%s|%s|%s|%d|%d|%.3f|%.1f|%.1f|%.1f|%.1f|%.1f|%.1f|%d' % (
                cls, occ.fullPathName, b.name, linked(occ), depth, b.physicalProperties.volume, x0, x1, y0, y1, z0, z1, inbox))
        except Exception:
            print('ERR %s/%s %s' % (occ.fullPathName, b.name, traceback.format_exc().splitlines()[-1]))
# body ที่อยู่ใน root ตรง ๆ
for i in range(root.bRepBodies.count):
    b = root.bRepBodies.item(i)
    bb = b.boundingBox
    print('ROOTBODY|%s|z %.1f-%.1f' % (b.name, bb.minPoint.z * 10, bb.maxPoint.z * 10))
print('OCC top-level:')
for i in range(root.occurrences.count):
    o = root.occurrences.item(i)
    t = o.transform.translation
    print('TOP|%s|bodies %d|children %d|t %.1f %.1f %.1f' % (o.name, o.bRepBodies.count, o.childOccurrences.count, t.x * 10, -t.y * 10, t.z * 10))
print('timeline count', design.timeline.count, 'marker', design.timeline.markerPosition)
print('สรุป', cnt)
