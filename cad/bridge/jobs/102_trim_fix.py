# งาน 102 (2026-11-20): รันชิ้นตกแต่ง v1.1 (แผงกันมองไม่ทับซี่พื้น) + Pan-Tilt (ชิ้นจำลองไม่ทับกันเอง) + ใส่สี ใหม่ → save หลังแต่ละขั้นที่ผ่าน, หยุดทันทีถ้า error (ไม่ save)
# จากนั้น: ซ่อน Section Analysis ทั้งหมด, ตรวจชน (interference) ทุก body, ถ่ายภาพ 4 มุม
import os, traceback
app = adsk.core.Application.get()
STEPS = ['AddStyleTrimV1', 'ImportOldPanTiltV1', 'ColorPartsV1']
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
