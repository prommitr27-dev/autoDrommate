# งาน 108 (2026-11-20): ขยายช่องล้อพื้น A + สวิตช์ KCD4/รางฟิวส์ + สี → save → ตรวจชน → วัดระยะยาง-พื้น A → ภาพ
# จากนั้น: ซ่อน Section Analysis ทั้งหมด, ตรวจชน (interference) ทุก body, ถ่ายภาพ 4 มุม
import os, traceback
app = adsk.core.Application.get()
STEPS = ['WidenWheelNotchV1', 'AddFuseSwitchV1', 'ColorPartsV1']
ok_all = True
for s in STEPS:
    p = os.path.join(REPO_CAD, 'fusion_scripts', s, s + '.py')
    g = {'__name__': '__job__', '__file__': p, 'BRIDGE': True}
    print('==== %s' % s)
    try:
        exec(compile(open(p, encoding='utf-8').read(), p, 'exec'), g)
        g['run'](None)
        print(g.get('LAST_MSG', '(no message)'))
        try:
            app.activeDocument.save('autoDrommate: ' + s)
            print('saved')
        except Exception:
            print('[save failed]\n' + traceback.format_exc())
    except Exception:
        print('[ERROR] หยุด ไม่ save\n' + traceback.format_exc())
        ok_all = False
        break

design = adsk.fusion.Design.cast(app.activeProduct)
root = design.rootComponent
# ซ่อน section analysis
try:
    n = 0
    for i in range(design.analyses.count):
        a = design.analyses.item(i)
        try:
            a.isLightBulbOn = False
            n += 1
        except Exception:
            pass
    print('ซ่อน analysis %d รายการ' % n)
except Exception:
    print('[hide analyses failed]\n' + traceback.format_exc())

if ok_all:
    # ตรวจชน
    try:
        bodies = adsk.core.ObjectCollection.create()
        names = {}
        for occ in root.allOccurrences:
            if not occ.isLightBulbOn:
                continue
            for i in range(occ.bRepBodies.count):
                b = occ.bRepBodies.item(i)
                if b.isSolid and b.isLightBulbOn:
                    bodies.add(b)
        for i in range(root.bRepBodies.count):
            b = root.bRepBodies.item(i)
            if b.isSolid:
                bodies.add(b)
        print('ตรวจชน %d bodies' % bodies.count)
        ii = design.createInterferenceInput(bodies)
        try:
            ii.areCoincidentFacesIncluded = False
        except Exception:
            pass
        res = design.analyzeInterference(ii)

        def nm(e):
            try:
                oc = e.assemblyContext
                return (oc.component.name if oc else 'root') + ' / ' + e.name
            except Exception:
                return str(e)
        rows = []
        for j in range(res.count):
            r = res.item(j)
            try:
                v = r.interferenceBody.volume * 1000.0
            except Exception:
                v = -1
            rows.append((v, nm(r.entityOne), nm(r.entityTwo)))
        rows.sort(reverse=True)
        print('ชนทั้งหมด %d คู่' % len(rows))
        for (v, a, b) in rows:
            print('  %.1f mm3 | %s  x  %s' % (v, a, b))
    except Exception:
        print('[interference failed]\n' + traceback.format_exc())


# วัดระยะต่ำสุด ยาง → Floor_A (พร้อมจุด) ทั้งสองข้าง
try:
    fa = None
    tyres = []
    for occ in root.allOccurrences:
        for i in range(occ.bRepBodies.count):
            b = occ.bRepBodies.item(i)
            if b.name == 'Floor_A':
                fa = b
            if '65mm' in occ.fullPathName and 21.0 < b.volume < 23.0:
                tyres.append(b)
    mm = app.measureManager
    for t in tyres:
        r = mm.measureMinimumDistance(t, fa)
        p1, p2 = r.positionOne, r.positionTwo
        print('ยาง→Floor_A %.2f mm ที่ยาง (%.1f, %.1f, %.1f) พื้น (%.1f, %.1f, %.1f)' % (r.value * 10, p1.x * 10, -p1.y * 10, p1.z * 10, p2.x * 10, -p2.y * 10, p2.z * 10))
    for nm in ('Motor_Bracket_L (25GA L)', 'Motor_Bracket_R (25GA L)'):
        for occ in root.allOccurrences:
            b = occ.bRepBodies.itemByName(nm)
            if b:
                r = mm.measureMinimumDistance(b, fa)
                print('%s→Floor_A %.2f mm (0 = วางบนพื้นปกติ)' % (nm, r.value * 10))
except Exception:
    print('[measure failed]\n' + traceback.format_exc())

# ภาพ
vp = app.activeViewport
for (tag, ori) in (('iso_tr', adsk.core.ViewOrientations.IsoTopRightViewOrientation),
                   ('iso_tl', adsk.core.ViewOrientations.IsoTopLeftViewOrientation),
                   ('iso_br', adsk.core.ViewOrientations.IsoBottomRightViewOrientation),
                   ('right', adsk.core.ViewOrientations.RightViewOrientation),
                   ('front', adsk.core.ViewOrientations.FrontViewOrientation)):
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
        print('[image %s failed]\n' % tag + traceback.format_exc())
