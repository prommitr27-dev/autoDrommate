# งาน 132 (2026-11-25): Joo "เปิดโครงให้ครบ" — เปิดการแสดงผลทุก body/occurrence ที่ถูกซ่อน (Deck_Rear, Cover_Front, Cover_Rear ฯลฯ) แล้ว save
# ไม่แก้รูปทรง แค่ lightbulb; sketch / construction ไม่แตะ
import traceback
app = adsk.core.Application.get()
design = adsk.fusion.Design.cast(app.activeProduct)
root = design.rootComponent
n = 0
try:
    for o in root.allOccurrences:
        if not o.isLightBulbOn:
            o.isLightBulbOn = True
            n += 1
            print('เปิด occurrence', o.fullPathName)
    comps = [root] + [o.component for o in root.allOccurrences]
    seen = set()
    for c in comps:
        if c.entityToken in seen:
            continue
        seen.add(c.entityToken)
        for i in range(c.bRepBodies.count):
            b = c.bRepBodies.item(i)
            if not b.isLightBulbOn:
                b.isLightBulbOn = True
                n += 1
                print('เปิด body', c.name, '/', b.name)
    if root.isBodiesFolderLightBulbOn is False:
        root.isBodiesFolderLightBulbOn = True
    print('เปิดทั้งหมด %d รายการ' % n)
    app.activeDocument.save('autoDrommate: show all bodies (132)')
    print('saved')
except Exception:
    print('[ERROR] ไม่ save\n' + traceback.format_exc())
    raise
vp = app.activeViewport
VO = adsk.core.ViewOrientations
for tag, ori in (('iso_tr', VO.IsoTopRightViewOrientation), ('iso_tl', VO.IsoTopLeftViewOrientation), ('front', VO.FrontViewOrientation)):
    try:
        cam = vp.camera
        cam.viewOrientation = ori
        cam.isFitView = True
        vp.camera = cam
        vp.refresh()
        adsk.doEvents()
        vp.saveAsImageFile(RESULT_PREFIX + '_' + tag + '.png', 1600, 1000)
        print('ภาพ', tag)
    except Exception:
        print('[image %s failed]' % tag)
