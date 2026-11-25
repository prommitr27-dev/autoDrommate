"""สร้าง cad/bridge/jobs/129_wiring_v1.py จาก wiring_v1.py (ข้อมูลฝังในไฟล์ job)"""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import wiring_v1 as w
data = dict(cables=[dict(id=c['id'], grp=c['grp'], name=c['name'], path=c['path'], d=c['d']) for c in w.C],
            groups={k: v[1] for k, v in w.GROUPS.items()}, dummies=w.NEW_DUMMIES, holes=w.POWER_BOARD_HOLES)
HEAD = '''# งาน 129 (2026-11-25): วาดสายไฟทุกเส้นลงแบบ (สร้างจาก cad/wiring/wiring_v1.py — แก้ที่นั่นแล้วสร้างใหม่ ห้ามแก้ไฟล์นี้ตรง)
# 1) component ใหม่ "Wiring v1" : สาย 37 เส้นเป็นท่อตามเส้นทาง สีตามระบบ + ชิ้นจำลอง power board / โมดูล MOSFET แปรง
# 2) เจาะรู M3 Ø3.2 สองรูใน Deck_Rear ยึด power board
# 3) save → ตรวจชน (สาย/ชิ้นใหม่ กับชิ้นอื่น) → ภาพรวม + ภาพแยกกลุ่ม (ซ่อนฝา/ชั้นบนชั่วคราว ไม่ save การซ่อน)
import os, json, traceback
DATA = json.loads(%r)
'''
BODY = r'''
app = adsk.core.Application.get()
design = adsk.fusion.Design.cast(app.activeProduct)
root = design.rootComponent
tl = design.timeline
start = tl.markerPosition
TAG = 'wiring_v1'
tbm = adsk.fusion.TemporaryBRepManager.get()
FO = adsk.fusion.FeatureOperations
M = lambda x, y, z: adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)


def base_app():
    for i in range(app.materialLibraries.count):
        lib = app.materialLibraries.item(i)
        for j in range(lib.appearances.count):
            a = lib.appearances.item(j)
            if 'Plastic' in a.name and 'Matte' in a.name:
                for k in range(a.appearanceProperties.count):
                    if adsk.core.ColorProperty.cast(a.appearanceProperties.item(k)):
                        return a
    raise RuntimeError('ไม่พบ appearance ตั้งต้น')


def get_app(name, rgb, base):
    a = design.appearances.itemByName(name)
    if a is None:
        a = design.appearances.addByCopy(base, name)
    for k in range(a.appearanceProperties.count):
        cp = adsk.core.ColorProperty.cast(a.appearanceProperties.item(k))
        if cp:
            cp.value = adsk.core.Color.create(rgb[0], rgb[1], rgb[2], 255)
            break
    return a


def tube(path, d):
    body = None
    r = d / 20.0
    for i in range(len(path) - 1):
        p0, p1 = M(*path[i]), M(*path[i + 1])
        if p0.distanceTo(p1) < 1e-4:
            continue
        seg = tbm.createCylinderOrCone(p0, r, p1, r)
        if body is None:
            body = seg
        else:
            tbm.booleanOperation(body, seg, adsk.fusion.BooleanTypes.UnionBooleanType)
    for p in path[1:-1]:
        tbm.booleanOperation(body, tbm.createSphere(M(*p), r), adsk.fusion.BooleanTypes.UnionBooleanType)
    return body


def box(x0, y0, z0, x1, y1, z1):
    obb = adsk.core.OrientedBoundingBox3D.create(M((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), adsk.core.Vector3D.create(1, 0, 0),
                                                 adsk.core.Vector3D.create(0, 1, 0), abs(x1 - x0) / 10, abs(y1 - y0) / 10, abs(z1 - z0) / 10)
    return tbm.createBox(obb)


built = False
try:
    if design.attributes.itemByName('autoDrommate', TAG):
        print('ทำไปแล้ว (ข้ามการสร้าง แต่ยังถ่ายภาพ)')
    else:
        base = base_app()
        apps = {g: get_app('AD wire ' + g, rgb, base) for g, rgb in DATA['groups'].items()}
        orange = design.appearances.itemByName('AD stand-in (not a made part)')
        occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        comp = occ.component
        comp.name = 'Wiring v1 (dummy cables, see 22_WIRING_GUIDE)'
        bf = comp.features.baseFeatures.add()
        bf.startEdit()
        names = []
        try:
            for c in DATA['cables']:
                comp.bRepBodies.add(tube(c['path'], c['d']), bf)
                names.append(('%s %s' % (c['id'], c['name']), apps[c['grp']]))
            for d in DATA['dummies']:
                comp.bRepBodies.add(box(*d[1:]), bf)
                names.append((d[0], orange))
        finally:
            bf.finishEdit()
        for i, (nm, ap) in enumerate(names):
            b = bf.bodies.item(i)
            b.name = nm[:250]
            if ap:
                b.appearance = ap
        print('สร้างสาย %d เส้น + ชิ้นจำลอง %d' % (len(DATA['cables']), len(DATA['dummies'])))
        # รู M3 ใน Deck_Rear
        dc = drear = None
        for o in root.allOccurrences:
            b = o.component.bRepBodies.itemByName('Deck_Rear')
            if b:
                dc, drear = o.component, b
        bf2 = dc.features.baseFeatures.add()
        bf2.startEdit()
        try:
            for (x, y) in DATA['holes']:
                dc.bRepBodies.add(tbm.createCylinderOrCone(M(x, y, 45), 0.16, M(x, y, 65), 0.16), bf2)
        finally:
            bf2.finishEdit()
        col = adsk.core.ObjectCollection.create()
        for i in range(bf2.bodies.count):
            col.add(bf2.bodies.item(i))
        v0 = drear.volume
        ci = dc.features.combineFeatures.createInput(dc.bRepBodies.itemByName('Deck_Rear'), col)
        ci.operation = FO.CutFeatureOperation
        ci.isKeepToolBodies = False
        dc.features.combineFeatures.add(ci)
        print('Deck_Rear รู M3 x2: %+.1f mm3' % ((dc.bRepBodies.itemByName('Deck_Rear').volume - v0) * 1000))
        design.attributes.add('autoDrommate', TAG, '1')
        app.activeDocument.save('autoDrommate: wiring v1 (129)')
        print('saved')
        built = True
except Exception:
    tl.markerPosition = start
    tl.deleteAllAfterMarker()
    print('[ERROR] ย้อนแล้ว ไม่ save\n' + traceback.format_exc())
    raise

wcomp = None
for o in root.allOccurrences:
    if o.component.name.startswith('Wiring v1'):
        wocc, wcomp = o, o.component

# ตรวจชน: สาย/ชิ้นใหม่ กับชิ้นอื่น (สายชนสายไม่นับ — มัดรวมกันจริง)
try:
    bodies = adsk.core.ObjectCollection.create()
    for o in root.allOccurrences:
        for i in range(o.bRepBodies.count):
            if o.bRepBodies.item(i).isSolid:
                bodies.add(o.bRepBodies.item(i))
    ii = design.createInterferenceInput(bodies)
    ii.areCoincidentFacesIncluded = False
    res = design.analyzeInterference(ii)
    rows = []
    for j in range(res.count):
        r = res.item(j)
        a, b = r.entityOne, r.entityTwo
        wa = a.parentComponent.name == wcomp.name
        wb = b.parentComponent.name == wcomp.name
        if wa and wb:
            continue
        if not (wa or wb):
            continue
        w_, o_ = (a, b) if wa else (b, a)
        rows.append((r.interferenceBody.volume * 1000, w_.name, o_.parentComponent.name + ' / ' + o_.name))
    rows.sort(reverse=True)
    print('สาย/ชิ้นใหม่ ชนชิ้นอื่น %d คู่' % len(rows))
    for v, a, b in rows:
        print('  %.1f mm3 | %s  x  %s' % (v, a, b))
except Exception:
    print('[interference failed]\n' + traceback.format_exc())

# ภาพ: ซ่อนฝา/Pan-Tilt/ชั้นบน ชั่วคราว
hide_words = ('Cover_Front', 'Cover_Rear', 'Face_Plate', 'Eye_', 'Fender_', 'Stripe_', 'Front_Grille', 'Fan_Cover', 'Skirt_')
vp = app.activeViewport
changed = []
def setvis(pred, on):
    for o in root.allOccurrences:
        if o.component.name == wcomp.name:
            continue
        for i in range(o.component.bRepBodies.count):
            b = o.component.bRepBodies.item(i)
            if pred(o, b) and b.isLightBulbOn != on:
                changed.append((b, b.isLightBulbOn))
                b.isLightBulbOn = on
def shot(tag, ori):
    try:
        cam = vp.camera
        cam.viewOrientation = ori
        cam.isFitView = True
        vp.camera = cam
        vp.refresh()
        adsk.doEvents()
        vp.saveAsImageFile(RESULT_PREFIX + '_' + tag + '.png', 1800, 1200)
        print('ภาพ', tag)
    except Exception:
        print('[image %s failed] %s' % (tag, traceback.format_exc().splitlines()[-1]))
VO = adsk.core.ViewOrientations
try:
    for i in range(design.analyses.count):
        design.analyses.item(i).isLightBulbOn = False
except Exception:
    pass
setvis(lambda o, b: any(w in b.name for w in hide_words) or 'PanTilt' in o.component.name, False)
setvis(lambda o, b: b.name == 'Deck_Rear', True)
shot('all_iso_tr', VO.IsoTopRightViewOrientation)
shot('all_iso_tl', VO.IsoTopLeftViewOrientation)
shot('all_top', VO.TopViewOrientation)
# ชั้นล่าง: ซ่อนชั้นบนด้วย
setvis(lambda o, b: b.name in ('Deck_Front', 'Deck_Rear'), False)
shot('lower_top', VO.TopViewOrientation)
shot('lower_iso_tr', VO.IsoTopRightViewOrientation)
setvis(lambda o, b: b.name in ('Deck_Front', 'Deck_Rear'), True)
# แยกกลุ่ม
for g in DATA['groups']:
    for i in range(wcomp.bRepBodies.count):
        b = wcomp.bRepBodies.item(i)
        cid = b.name.split(' ')[0]
        grp = next((c['grp'] for c in DATA['cables'] if c['id'] == cid), None)
        b.isLightBulbOn = (grp == g) or grp is None
    shot('grp_%s_top' % g, VO.TopViewOrientation)
    shot('grp_%s_iso' % g, VO.IsoTopRightViewOrientation)
for i in range(wcomp.bRepBodies.count):
    wcomp.bRepBodies.item(i).isLightBulbOn = True
for b, v in reversed(changed):
    try:
        b.isLightBulbOn = v
    except Exception:
        pass
print('คืนการแสดงผลเดิมแล้ว (ไม่ save การซ่อน)')
'''
out = HEAD % json.dumps(data, ensure_ascii=False) + BODY
p = os.path.join(os.path.dirname(__file__), '..', 'bridge', 'jobs', '129_wiring_v1.py')
open(p, 'w', encoding='utf-8').write(out)
print(os.path.normpath(p))
