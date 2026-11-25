# งาน 136 (2026-11-25): วาดผังลากเส้นใหม่ ขยายระยะเส้นในช่องจาก 1.27 เป็น 2.54 mm ให้โล่งขึ้น (Joo: "ลุย")
# ทำเฉพาะเมื่อเอกสารที่เปิดอยู่เป็น Schematic ชื่อ autoDrommate_schematic_v1 (จากงาน 134) หรือ Untitled ที่ยังไม่ save
# 1) ล้างแผ่นเดิม (cad/wiring/clear_sheet.scr)  2) runScript ผังใหม่  3) export ภาพ  4) save เป็นเวอร์ชันใหม่ (เวอร์ชันเดิมยังอยู่ใน history)
import os, traceback
doc = app.activeDocument
prod = app.activeProduct
ptype = prod.objectType if prod else None
print('เอกสาร:', doc.name if doc else None, '| ชนิด:', ptype, '| saved เคย:', doc.isSaved if doc else None)
if not doc or 'Schematic' not in str(ptype):
    raise RuntimeError('เอกสารที่เปิดอยู่ไม่ใช่ Schematic: ไม่ทำอะไร')
is_v1 = doc.name.startswith('autoDrommate_schematic_v1')
is_new = (not doc.isSaved) and doc.name.startswith('Untitled')
if not (is_v1 or is_new):
    raise RuntimeError('เอกสารนี้ไม่ใช่ autoDrommate_schematic_v1 หรือ Untitled (%s): ไม่แตะ' % doc.name)
W = os.path.join(REPO_CAD, 'wiring')
for name in ('clear_sheet.scr', 'autoDrommate_schematic_v1.scr'):
    scr = os.path.join(W, name).replace('\\', '/')
    print('สคริปต์:', scr, os.path.exists(scr))
    out = app.executeTextCommand('Electron.runScript "%s"' % scr)
    print('runScript ->', repr(out)[:300])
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
    if is_v1:
        ok = doc.save('routed wires between pins (job 136)')
    else:
        ok = doc.saveAs('autoDrommate_schematic_v1', app.data.activeProject.rootFolder, 'autoDrommate wiring schematic v1 routed (job 136)', '')
    print('save ->', ok, '| project:', app.data.activeProject.name)
except Exception:
    print('[save failed]\n' + traceback.format_exc())
