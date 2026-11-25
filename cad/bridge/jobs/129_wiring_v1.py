# งาน 129 (2026-11-25): วาดสายไฟทุกเส้นลงแบบ (สร้างจาก cad/wiring/wiring_v1.py — แก้ที่นั่นแล้วสร้างใหม่ ห้ามแก้ไฟล์นี้ตรง)
# 1) component ใหม่ "Wiring v1" : สาย 37 เส้นเป็นท่อตามเส้นทาง สีตามระบบ + ชิ้นจำลอง power board / โมดูล MOSFET แปรง
# 2) เจาะรู M3 Ø3.2 สองรูใน Deck_Rear ยึด power board
# 3) save → ตรวจชน (สาย/ชิ้นใหม่ กับชิ้นอื่น) → ภาพรวม + ภาพแยกกลุ่ม (ซ่อนฝา/ชั้นบนชั่วคราว ไม่ save การซ่อน)
import os, json, traceback
DATA = json.loads('{"cables": [{"id": "P1", "grp": "BAT", "name": "แบต + → ฟิวส์ 10 A", "path": [[172, 239, 30], [155, 236, 34], [155, 234, 64], [137, 226, 62]], "d": 3.0}, {"id": "P2", "grp": "BAT", "name": "แบต − → GND รวม (power board)", "path": [[178, 239, 30], [158, 236, 34], [158, 232, 64], [175, 200, 66], [176, 158, 66]], "d": 3.0}, {"id": "P3", "grp": "BAT", "name": "ฟิวส์ → สวิตช์ KCD4", "path": [[97, 226, 62], [95, 214, 66], [118, 214, 72], [118, 219, 80]], "d": 3.0}, {"id": "P4", "grp": "BAT", "name": "สวิตช์ KCD4 → power board BUS+", "path": [[132, 219, 80], [132, 210, 70], [140, 190, 66], [154, 158, 66]], "d": 3.0}, {"id": "P5", "grp": "BAT", "name": "BUS+ → ปุ่ม E-stop → MOT+ (ไปกลับ 2 เส้น)", "path": [[172, 158, 66], [178, 185, 70], [185, 200, 76], [185, 205, 78]], "d": 3.5}, {"id": "P6", "grp": "BAT", "name": "ท่อไฟ power board → โซน buck (4 เส้น)", "path": [[160, 158, 66], [150, 130, 64], [95, 128, 64], [95, 25, 64]], "d": 4.0}, {"id": "P6a", "grp": "BAT", "name": "กิ่ง → MINI560 (Pi) IN", "path": [[95, 51, 64], [76, 51, 61]], "d": 2.5}, {"id": "P6b", "grp": "BAT", "name": "กิ่ง → MINI560 (servo) IN + EN", "path": [[95, 76, 64], [76, 76, 61]], "d": 2.5}, {"id": "P6c", "grp": "BAT", "name": "กิ่ง → Mini360 IN", "path": [[95, 97, 64], [60, 97, 60]], "d": 2.0}, {"id": "P6d", "grp": "BAT", "name": "กิ่ง → XL4005 IN + EN", "path": [[95, 25, 64], [86, 25, 66]], "d": 2.5}, {"id": "M1", "grp": "MOT", "name": "XL4005 OUT 6 V → MDD3A VIN (ผ่าน W1)", "path": [[42, 30, 64], [34, 34, 64], [34, 100, 64], [115, 104, 64], [115, 104, 42], [110, 136, 26]], "d": 3.5}, {"id": "M2", "grp": "MOT", "name": "6 V → โมดูล MOSFET แปรง (กิ่งจาก W1)", "path": [[118, 104, 64], [160, 108, 64], [162, 108, 64]], "d": 2.5}, {"id": "M3", "grp": "MOT", "name": "MDD3A M1A/M1B → มอเตอร์ล้อซ้าย", "path": [[101, 150, 20], [85, 130, 30], [83, 112, 30]], "d": 3.0}, {"id": "M4", "grp": "MOT", "name": "MDD3A M2A/M2B → มอเตอร์ล้อขวา", "path": [[149, 150, 20], [165, 130, 30], [167, 112, 30]], "d": 3.0}, {"id": "M5", "grp": "MOT", "name": "โมดูล MOSFET → มอเตอร์แปรง N20 (ผ่าน W3)", "path": [[194, 108, 64], [199, 90, 64], [199, 88, 45], [205, 55, 45], [215, 45, 40], [220, 38, 20]], "d": 2.5}, {"id": "V1", "grp": "5V", "name": "MINI560 (Pi) OUT → Pi 5 USB-C", "path": [[42, 51, 61], [36, 51, 64], [36, 140, 64], [40, 150, 66]], "d": 3.0}, {"id": "V2", "grp": "5V", "name": "MINI560 (servo) OUT → แผงเซอร์โว", "path": [[75, 76, 61], [105, 70, 62]], "d": 3.0}, {"id": "V3", "grp": "5V", "name": "Mini360 OUT → ESP32 5V/VIN", "path": [[59, 100, 60], [100, 116, 64], [150, 116, 64], [156, 90, 64], [165, 78, 64]], "d": 2.5}, {"id": "V4", "grp": "5V", "name": "Mini360 OUT → พัดลม 40 mm", "path": [[50, 102, 61], [50, 128, 80], [62, 225, 80], [62, 232, 80]], "d": 2.0}, {"id": "S1", "grp": "SIG", "name": "ESP32 → MDD3A PWM (ผ่าน W1)", "path": [[160, 60, 64], [156, 96, 64], [133, 104, 64], [133, 104, 42], [135, 136, 26]], "d": 3.0}, {"id": "S2", "grp": "SIG", "name": "ESP32 → แผงเซอร์โว (สัญญาณ Pan/Tilt)", "path": [[160, 40, 64], [146, 60, 64], [133, 76, 64]], "d": 2.0}, {"id": "S3", "grp": "SIG", "name": "ESP32 → โมดูล MOSFET แปรง", "path": [[185, 80, 64], [185, 100, 64]], "d": 1.8}, {"id": "S4", "grp": "SIG", "name": "ESP32 ↔ power board (EN, วัดแบต, อ่าน E-stop)", "path": [[205, 70, 64], [212, 90, 64], [212, 130, 64], [195, 160, 66]], "d": 2.5}, {"id": "S5", "grp": "SIG", "name": "ESP32 → ไฟสถานะ LED แดง/เขียว (บนฝาท้าย)", "path": [[200, 75, 64], [215, 95, 66], [215, 140, 70], [165, 195, 90], [160, 208, 108]], "d": 2.0}, {"id": "S6", "grp": "SIG", "name": "Pi GPIO → power board (ตัด EN สำรอง)", "path": [[105, 200, 64], [130, 185, 66], [152, 172, 66]], "d": 1.8}, {"id": "E1", "grp": "SENS", "name": "Encoder ล้อซ้าย → ESP32 (ผ่าน W1)", "path": [[84, 106, 32], [112, 108, 40], [120, 106, 42], [120, 106, 64], [158, 96, 64], [163, 55, 64]], "d": 2.5}, {"id": "E2", "grp": "SENS", "name": "Encoder ล้อขวา → ESP32 (ผ่าน W1)", "path": [[166, 106, 32], [138, 108, 40], [130, 106, 42], [130, 106, 64], [160, 96, 64], [165, 50, 64]], "d": 2.5}, {"id": "E3", "grp": "SENS", "name": "IMU BNO055 → ESP32 I2C (ผ่าน W1)", "path": [[125, 112, 13], [125, 108, 30], [125, 104, 42], [125, 104, 64], [157, 95, 64], [162, 30, 64]], "d": 2.5}, {"id": "T1", "grp": "SENS", "name": "ToF หน้าซ้าย + IR ซ้าย → ESP32 (ใต้ชั้น ผ่าน W3)", "path": [[34, 8, 36], [34, 14, 45], [195, 14, 45], [199, 60, 45], [199, 88, 45], [199, 88, 64], [195, 76, 64]], "d": 3.0}, {"id": "T1i", "grp": "SENS", "name": "IR ซ้าย → ขึ้นไปรวมสาย T1", "path": [[30, 7.6, 5], [30, 9, 30], [34, 12, 40]], "d": 1.6}, {"id": "T2", "grp": "SENS", "name": "ToF หน้าขวา + IR ขวา → ESP32 (ผ่าน W3)", "path": [[216, 8, 36], [216, 14, 45], [199, 16, 45]], "d": 3.0}, {"id": "T2i", "grp": "SENS", "name": "IR ขวา → ขึ้นไปรวมสาย T2", "path": [[220, 7.6, 5], [220, 9, 30], [216, 12, 40]], "d": 1.6}, {"id": "T3", "grp": "SENS", "name": "ToF ข้างซ้าย (ต่ำ) → ESP32 (ผ่าน W1)", "path": [[31, 168, 17], [55, 168, 30], [60, 135, 42], [110, 110, 42], [122, 104, 44], [122, 104, 64], [158, 94, 64], [162, 45, 64]], "d": 2.5}, {"id": "T4", "grp": "SENS", "name": "ToF ข้างขวา (ต่ำ) → ESP32 (ผ่าน W3)", "path": [[219, 168, 17], [198, 168, 30], [198, 130, 42], [199, 95, 45], [199, 88, 45]], "d": 2.5}, {"id": "U1", "grp": "USB", "name": "ESP32 USB → Pi 5 USB-A", "path": [[185, 12, 64], [150, 22, 66], [150, 128, 66], [118, 150, 70], [112, 185, 70]], "d": 4.0}, {"id": "U2", "grp": "USB", "name": "Brio (บน Pan-Tilt) → Pi 5 USB-A", "path": [[100, 79, 268], [100, 79, 200], [112, 77, 150], [112, 77, 70], [112, 128, 66], [112, 190, 68]], "d": 4.5}, {"id": "U3", "grp": "5V", "name": "แผงเซอร์โว → เซอร์โว Pan / Tilt (สายเดิมของ MG996R)", "path": [[128, 76, 66], [128, 77, 115], [146, 79, 160], [150, 79, 210]], "d": 3.0}], "groups": {"BAT": [220, 30, 30], "MOT": [240, 200, 0], "5V": [255, 120, 0], "SIG": [40, 170, 60], "SENS": [30, 110, 230], "USB": [120, 120, 120]}, "dummies": [["Power board (perfboard 50x30): BUS+/MOT+/GND terminals, 2 dividers, EN pull-down, Pi-kill NPN", 150, 150, 60.0, 200, 180, 61.6], ["Power board screw terminals x9 (5 mm pitch) [assumed]", 152, 151, 61.6, 198, 159, 71.6], ["Brush MOSFET module 34x17 [assumed size]", 160, 100, 59.0, 194, 117, 61.0], ["Brush MOSFET module parts (MOSFET + terminals) [assumed]", 162, 102, 61.0, 192, 115, 69.0]], "holes": [[154, 176], [196, 154]]}')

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
