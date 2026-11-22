# งาน 114 (2026-11-23): เอา ToF ซ้าย (งาน 113) ออก — Joo: "ถ้าจะเพิ่มจะบอก"
# ลบเฉพาะ timeline 456–465 หลังตรวจชื่อครบทุกรายการ (ถ้าไม่ตรงหยุด ไม่ลบ ไม่ save) + ลบ attribute left_tof_v1
import traceback
app = adsk.core.Application.get()
design = adsk.fusion.Design.cast(app.activeProduct)
root = design.rootComponent
tl = design.timeline
EXP = {456: 'Base Feature3', 457: 'Combine2', 458: 'Base Feature4', 459: 'Combine3',
       460: 'Base Feature3', 461: 'Combine2', 462: 'Base Feature4', 463: 'Combine3', 465: 'Base Feature1'}
ok = tl.count == 466 and tl.markerPosition == 466
print('timeline count %d marker %d' % (tl.count, tl.markerPosition))
names = {}
for i in range(456, 466):
    it = tl.item(i)
    try:
        names[i] = it.name
    except Exception:
        names[i] = '?'
    print(i, names[i])
for i, n in EXP.items():
    if names.get(i) != n:
        ok = False
        print('ไม่ตรง', i, names.get(i), '!=', n)
if 'left ToF' not in names.get(464, ''):
    ok = False
    print('464 ไม่ใช่ occurrence ToF ซ้าย:', names.get(464))
if not ok:
    print('[STOP] ไม่ลบอะไร ไม่ save')
else:
    try:
        for i in range(465, 455, -1):
            tl.item(i).entity.deleteMe()
        for occ in root.allOccurrences:
            a = occ.component.attributes.itemByName('autoDrommate', 'left_tof_v1')
            if a:
                a.deleteMe()
        for n in ('Skirt_FL', 'Skirt_RL'):
            for occ in root.allOccurrences:
                b = occ.component.bRepBodies.itemByName(n)
                if b:
                    print('%s %.3f cm3 bodies %d attr %s' % (n, b.volume, occ.component.bRepBodies.count,
                          occ.component.attributes.itemByName('autoDrommate', 'left_tof_v1')))
        print('timeline ตอนนี้ %d' % tl.count)
        app.activeDocument.save('autoDrommate: remove left ToF (job 113)')
        print('saved')
    except Exception:
        print('[ERROR] ไม่ save\n' + traceback.format_exc())
