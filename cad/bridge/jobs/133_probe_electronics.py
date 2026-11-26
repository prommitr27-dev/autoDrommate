# งาน 133 (2026-11-25): อ่านอย่างเดียว — หาทางสั่ง Fusion Electronics จาก Python (เพื่อรันสคริปต์ผังวงจร .scr)
# ไม่สร้าง/แก้/save เอกสารใด แค่พิมพ์: ชนิดเอกสาร, รายการ text command ที่เกี่ยวกับ Electron/Script, ชนิด DocumentTypes
import traceback
print('activeDocument:', app.activeDocument.name if app.activeDocument else None)
try:
    print('activeProduct:', app.activeProduct.objectType if app.activeProduct else None)
except Exception:
    print('activeProduct: err', traceback.format_exc().splitlines()[-1])
print('DocumentTypes:', [k for k in dir(adsk.core.DocumentTypes) if not k.startswith('_')])
for cmd in ('TextCommands.List /hidden', 'TextCommands.List'):
    try:
        out = app.executeTextCommand(cmd)
        lines = [l for l in out.splitlines() if any(w in l.lower() for w in ('electron', 'script', 'eagle', 'schem', 'ulp'))]
        print('%s -> %d บรรทัดทั้งหมด, ที่เกี่ยว %d:' % (cmd, len(out.splitlines()), len(lines)))
        for l in lines[:200]:
            print('  ', l)
        break
    except Exception:
        print(cmd, 'err', traceback.format_exc().splitlines()[-1])
