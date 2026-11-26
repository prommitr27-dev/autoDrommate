# งาน 149 (2026-11-26): แก้ผลข้างเคียงจาก git pull บนเครื่อง DESKTOP-QSI1HTA เวลา 20:13
#   ClaudeBridge รันงาน 137 ซ้ำ → ลบ component "PCA9685 servo driver (dummy, Adafruit 815 size)" แล้วสร้างใหม่ครบ 5 ชิ้น + save
#   แต่งาน 146 เคยลบ board / servo headers / V+ screw terminal ออกแล้ว (แทนด้วยโมเดลจริง Adafruit 815) และยก C1 +0.6 mm
#   → ตอนนี้ dummy ซ้อนกับโมเดลจริง (137 log: ชน 2353 mm3)
# งานนี้ทำซ้ำขั้นตอนของ 146 เฉพาะส่วนนี้: ลบ 3 body นั้น, ยก C1 +0.6 mm, ตรวจชน C1/ปลั๊กกับทุกชิ้น > 1 mm3 = ย้อนกลับ ไม่ save
# และพิมพ์ชื่อชิ้นที่เลือกอยู่ (ถ้า Joo คลิกเสาไว้) แบบไม่แตะอะไร
import traceback
TAG = 'pca9685_dummy_rerun_fix_v1'
DEL = ('PCA9685 board', 'PCA9685 servo headers', 'PCA9685 V+ screw terminal')
design = adsk.fusion.Design.cast(app.activeProduct)
if design is None:
    raise RuntimeError('ยังไม่ได้เปิดแบบหุ่นใน Fusion: ไม่ทำอะไร (เปิดแบบแล้วให้ Claude ส่งงานใหม่)')
root = design.rootComponent
tl = design.timeline
tbm = adsk.fusion.TemporaryBRepManager.get()
INT = adsk.fusion.BooleanTypes.IntersectionBooleanType

def mm_bb(bb):
    return 'x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (bb.minPoint.x * 10, bb.maxPoint.x * 10, -bb.maxPoint.y * 10, -bb.minPoint.y * 10, bb.minPoint.z * 10, bb.maxPoint.z * 10)

sel = app.userInterface.activeSelections
print('เลือกอยู่ %d ชิ้น' % sel.count)
for i in range(sel.count):
    e = sel.item(i).entity
    try:
        oc = getattr(e, 'assemblyContext', None)
        comp = ''
        try:
            comp = e.parentComponent.name
        except Exception:
            pass
        print('SEL %s | %s | comp %s | path %s | %s' % (e.objectType, getattr(e, 'name', ''), comp, oc.fullPathName if oc else '', mm_bb(e.boundingBox)))
    except Exception:
        print('SEL ' + traceback.format_exc().splitlines()[-1])

if design.attributes.itemByName('autoDrommate', TAG):
    print('ทำไปแล้ว (ข้าม)')
else:
    start = tl.markerPosition
    try:
        occ = [o for o in root.allOccurrences if o.component.name.startswith('PCA9685 servo driver')]
        if len(occ) != 1:
            raise RuntimeError('เจอ component PCA9685 servo driver %d ตัว (คาด 1): ไม่ทำ' % len(occ))
        o = occ[0]
        comp = o.component
        gone = []
        for i in range(comp.bRepBodies.count - 1, -1, -1):
            b = comp.bRepBodies.item(i)
            if b.name.startswith(DEL):
                gone.append(b.name)
                comp.features.removeFeatures.add(b)
        print('ลบ dummy: %s' % ', '.join(gone))
        c1 = [comp.bRepBodies.item(i) for i in range(comp.bRepBodies.count) if comp.bRepBodies.item(i).name.startswith('C1 1000uF')]
        if c1 and c1[0].boundingBox.minPoint.z * 10 < 60.9:
            col = adsk.core.ObjectCollection.create()
            col.add(c1[0])
            mi = comp.features.moveFeatures.createInput2(col)
            mi.defineAsTranslateXYZ(adsk.core.ValueInput.createByReal(0), adsk.core.ValueInput.createByReal(0), adsk.core.ValueInput.createByReal(0.06), True)
            comp.features.moveFeatures.add(mi)
            print('C1 dummy ยก +0.6 mm (ขายืน เหนือชิ้น SMD)')
        # ตรวจชน: body ที่เหลือใน dummy กับทุก body อื่น
        mine, others = [], []
        for x in root.allOccurrences:
            if x.component.name.startswith('Wiring'):
                continue
            for j in range(x.component.bRepBodies.count):
                b = x.component.bRepBodies.item(j)
                if not b.isSolid:
                    continue
                t = tbm.copy(b)
                tbm.transform(t, x.transform2)
                (mine if x.fullPathName == o.fullPathName else others).append((x.component.name + ' / ' + b.name, t))
        hits = []
        for na, ta in mine:
            print('  เหลือ: %s  %s' % (na, mm_bb(ta.boundingBox)))
            for nb, tb in others:
                if not ta.boundingBox.intersects(tb.boundingBox):
                    continue
                a = tbm.copy(ta)
                tbm.booleanOperation(a, tb, INT)
                v = a.volume * 1000
                if v > 1.0:
                    hits.append('%s x %s: %.1f mm3' % (na, nb, v))
        print('ชน: %s' % (hits if hits else 'ไม่มี'))
        if hits:
            raise RuntimeError('ยังชนอยู่: ย้อนกลับ ไม่ save')
        design.attributes.add('autoDrommate', TAG, '1')
        app.activeDocument.save('autoDrommate: undo job 137 re-run, PCA9685 dummy board/headers/terminal removed again, C1 +0.6 (149)')
        print('saved')
    except Exception:
        print(traceback.format_exc())
        try:
            n = tl.markerPosition - start
            if n > 0:
                tl.item(start).rollTo(True)
                for k in range(tl.count - 1, start - 1, -1):
                    tl.item(k).deleteMe(True)
                print('[ย้อน timeline กลับ %d แล้ว ไม่ save]' % start)
        except Exception:
            print('[ย้อนไม่สำเร็จ] ' + traceback.format_exc().splitlines()[-1])
