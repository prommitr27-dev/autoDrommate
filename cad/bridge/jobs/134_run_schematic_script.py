# งาน 134 (2026-11-25): วาดผังวงจร autoDrommate ลงเอกสาร Electronics Schematic ที่เปิดอยู่ (Joo: "ทำ schematic ใน fusion ด้วย", "คุณทำเองเลย")
# ทำเฉพาะเมื่อเอกสารที่เปิดอยู่เป็น Schematic ที่ยังไม่เคย save (Untitled) ไม่แตะเอกสารอื่น
# 1) Electron.runScript cad/wiring/autoDrommate_schematic_v1.scr  2) export ภาพ  3) save เป็นไฟล์ใหม่ autoDrommate_schematic_v1 ในโปรเจกต์ที่เปิดอยู่
import os, traceback
doc = app.activeDocument
prod = app.activeProduct
ptype = prod.objectType if prod else None
print('เอกสาร:', doc.name if doc else None, '| ชนิด:', ptype, '| saved เคย:', doc.isSaved if doc else None)
if not doc or 'Schematic' not in str(ptype):
    raise RuntimeError('เอกสารที่เปิดอยู่ไม่ใช่ Schematic: ไม่ทำอะไร')
if doc.isSaved or not doc.name.startswith('Untitled'):
    raise RuntimeError('เอกสารนี้เคย save แล้ว (%s): ไม่วาดทับ' % doc.name)
scr = os.path.join(REPO_CAD, 'wiring', 'autoDrommate_schematic_v1.scr').replace('\\', '/')
print('สคริปต์:', scr, os.path.exists(scr))
out = app.executeTextCommand('Electron.runScript "%s"' % scr)
print('runScript ->', repr(out)[:500])
png = (RESULT_PREFIX + '_schematic.png').replace('\\', '/')
for cmd in ("EXPORT IMAGE '%s' 150;" % png, 'EXPORT IMAGE %s 150;' % png):
    try:
        r = app.executeTextCommand('Electron.run %s' % cmd)
        print('export ->', repr(r)[:200], os.path.exists(png))
        if os.path.exists(png):
            break
    except Exception:
        print('export err', traceback.format_exc().splitlines()[-1])
try:
    folder = app.data.activeProject.rootFolder
    ok = doc.saveAs('autoDrommate_schematic_v1', folder, 'autoDrommate wiring schematic v1 (job 134, from cad/wiring/schematic_v1.py)', '')
    print('saveAs ->', ok, '| project:', app.data.activeProject.name)
except Exception:
    print('[saveAs failed]\n' + traceback.format_exc())
