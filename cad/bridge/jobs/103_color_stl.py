# งาน 103 (2026-11-20): ใส่สีใหม่ (ชิ้นตกแต่ง infill 10% = เทาเข้ม, ตา/แถบ = ฟ้าสด) + ซ่อนเส้น sketch → save
# แล้ว export STL ทุกชิ้นที่พิมพ์เอง (ไม่รวมชิ้น linked/ชิ้นจำลอง) ไป cad/fusion_scripts/_export/stl/ (ไม่ขึ้น git)
# พิมพ์ขนาดกรอบ (mm) + ปริมาตร ของแต่ละชิ้นเพื่อเช็กฐานพิมพ์ 200 mm, แล้วถ่ายภาพ
import os, traceback
app = adsk.core.Application.get()
design = adsk.fusion.Design.cast(app.activeProduct)
root = design.rootComponent
ok = True
p = os.path.join(REPO_CAD, 'fusion_scripts', 'ColorPartsV1', 'ColorPartsV1.py')
g = {'__name__': '__job__', '__file__': p, 'BRIDGE': True}
try:
    exec(compile(open(p, encoding='utf-8').read(), p, 'exec'), g)
    g['run'](None)
    print(g.get('LAST_MSG', ''))
except Exception:
    ok = False
    print('[ERROR ColorParts] ไม่ save\n' + traceback.format_exc())

# ซ่อน sketch ทุกอัน (แค่การแสดงผล)
n = 0
comps = [root] + [o.component for o in root.allOccurrences]
seen = set()
for c in comps:
    if c.entityToken in seen:
        continue
    seen.add(c.entityToken)
    for i in range(c.sketches.count):
        try:
            if c.sketches.item(i).isLightBulbOn:
                c.sketches.item(i).isLightBulbOn = False
                n += 1
        except Exception:
            pass
print('ซ่อน sketch %d อัน' % n)
for i in range(design.analyses.count):
    try:
        design.analyses.item(i).isLightBulbOn = False
    except Exception:
        pass
if ok:
    try:
        app.activeDocument.save('autoDrommate: colours v2 + hide sketches')
        print('saved')
    except Exception:
        print('[save failed]\n' + traceback.format_exc())

# export STL
PREF = g.get('PRINTED', ('', 0, []))[2] + g.get('DECOR', ('', 0, []))[2] + g.get('ACCENT', ('', 0, []))[2]
out = os.path.join(REPO_CAD, 'fusion_scripts', '_export', 'stl')
os.makedirs(out, exist_ok=True)
em = design.exportManager

def linked(o):
    while o is not None:
        try:
            if o.isReferencedComponent:
                return True
        except Exception:
            pass
        o = o.assemblyContext
    return False

print('== STL (ชื่อ | กรอบ x y z mm | ด้านยาวสุด | ปริมาตร cm3)')
done = set()
for occ in root.allOccurrences:
    cn = occ.component.name
    if not any(cn.startswith(x) for x in PREF) or linked(occ):
        continue
    for i in range(occ.bRepBodies.count):
        b = occ.bRepBodies.item(i)
        if not b.isSolid:
            continue
        nm = (cn + ('' if occ.bRepBodies.count == 1 else '_' + b.name)).replace(' ', '_').replace(':', '_').replace('/', '_')
        if nm in done:
            continue
        done.add(nm)
        bb = b.boundingBox
        d = sorted([(bb.maxPoint.x - bb.minPoint.x) * 10, (bb.maxPoint.y - bb.minPoint.y) * 10, (bb.maxPoint.z - bb.minPoint.z) * 10])
        try:
            o = em.createSTLExportOptions(b, os.path.join(out, nm + '.stl'))
            o.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementMedium
            em.execute(o)
            st = 'ok'
        except Exception as e:
            st = 'FAIL ' + str(e)
        print('%s | %.1f x %.1f x %.1f | %.1f | %.2f | %s%s' % (nm, d[0], d[1], d[2], d[2], b.volume, st,
              '  ** เกิน 200 **' if d[2] > 200 or d[1] > 200 else ''))
print('STL ทั้งหมด %d ไฟล์ ใน %s' % (len(done), out))

vp = app.activeViewport
for (tag, ori) in (('iso_tr', adsk.core.ViewOrientations.IsoTopRightViewOrientation),
                   ('iso_tl', adsk.core.ViewOrientations.IsoTopLeftViewOrientation),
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
