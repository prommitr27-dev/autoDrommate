# งาน 131 (2026-11-25): ลบสายไฟ 3D ออกจากโมเดล (Joo: "เอาเส้นในโมเดลหุ่นออก")
# ลบทุกอย่างที่ job 129 เพิ่ม: component "Wiring v1" (สาย 37 เส้น + power board / โมดูล MOSFET จำลอง)
# และรู M3 2 รูใน Deck_Rear (ตำแหน่ง power board เดิมชนฝาท้าย) → ผังสายย้ายไปเป็น schematic ใน Fusion Electronics แทน
# ตรวจก่อนลบ: timeline 2 ชิ้นสุดท้ายต้องเป็น BaseFeature + Combine (cut) ของ component ที่มี Deck_Rear ไม่งั้นไม่แตะรู
import traceback
app = adsk.core.Application.get()
design = adsk.fusion.Design.cast(app.activeProduct)
root = design.rootComponent
tl = design.timeline
TAG = 'wiring_v1'
try:
    # 1) รูใน Deck_Rear
    dc = None
    for o in root.allOccurrences:
        if o.component.bRepBodies.itemByName('Deck_Rear'):
            dc = o.component
    v0 = dc.bRepBodies.itemByName('Deck_Rear').volume
    last = tl.item(tl.count - 1).entity
    prev = tl.item(tl.count - 2).entity
    cf = adsk.fusion.CombineFeature.cast(last)
    bf = adsk.fusion.BaseFeature.cast(prev)
    if cf and bf and cf.parentComponent == dc and bf.parentComponent == dc and cf.operation == adsk.fusion.FeatureOperations.CutFeatureOperation:
        cf.deleteMe()
        bf.deleteMe()
        print('ลบรู M3 ใน Deck_Rear: %+.1f mm3' % ((dc.bRepBodies.itemByName('Deck_Rear').volume - v0) * 1000))
    else:
        print('[ข้าม] timeline ท้ายไม่ใช่รูของ job 129: %s / %s' % (last.objectType if last else None, prev.objectType if prev else None))
    # 2) component สาย
    n = 0
    for o in list(root.occurrences):
        if o.component.name.startswith('Wiring v1'):
            nb = o.component.bRepBodies.count
            o.deleteMe()
            n += 1
            print('ลบ component สาย (%d body)' % nb)
    if n == 0:
        print('ไม่พบ component Wiring v1 (ลบไปแล้ว?)')
    a = design.attributes.itemByName('autoDrommate', TAG)
    if a:
        a.deleteMe()
    left = [o.component.name for o in root.allOccurrences if 'Wiring' in o.component.name]
    print('เหลือ component ชื่อ Wiring: %s' % left)
    app.activeDocument.save('autoDrommate: remove 3D wiring v1 (131)')
    print('saved')
except Exception:
    print('[ERROR] ไม่ save\n' + traceback.format_exc())
    raise

vp = app.activeViewport
cam = vp.camera
cam.viewOrientation = adsk.core.ViewOrientations.IsoTopRightViewOrientation
cam.isFitView = True
vp.camera = cam
vp.refresh()
adsk.doEvents()
vp.saveAsImageFile(RESULT_PREFIX + '_iso.png', 1600, 1000)
print('ภาพ iso')
