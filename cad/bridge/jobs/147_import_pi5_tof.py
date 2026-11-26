# งาน 147 (2026-11-26): ใส่โมเดลทางการ Pi 5 (raspberrypi.com, MIT) และ VL53L1X Pololu x4 (pololu.com) แทน dummy
#   (Joo: "อนุญาตให้โหลด STEP Pi 5 จาก raspberrypi.com และ VL53L1X จาก pololu.com"; ไฟล์โหลดบน JOOO, ที่มาใน cad/imports/vendor/SOURCES.md)
# วิธีเดียวกับงาน 146 (นำเข้า → คัดลอก body ใส่ transform เอง → component ใหม่ → ลบชิ้นนำเข้า)
# Pi 5: รู (3.5, 3.5)…(61.5, 52.5) ตรงเสาเดิม (33.48/91.48, 153.5/202.5), ผิวล่าง PCB z 60, USB/LAN หัน +x, GPIO ด้าน y 151–156
#   ตัดชิ้นเล็ก (ทุกด้าน < 2 mm) ทิ้งเพื่อลดจำนวน body (STEP มี 2689 solid)
# VL53L1X: PCB 12.7 x 17.78 หนา 1.02 ด้านชิ้นส่วน (มีชิป) หันเข้าเสา/ช่องมอง, รูห่าง 12.7 เยื้องจากศูนย์ 3.81 ตรงเสาเดิม
import os, traceback, zipfile
TAG = 'vendor_models_pi_tof_v1'
VEND = os.path.join(REPO_CAD, 'imports', 'vendor')
PI = os.path.join(VEND, 'RaspberryPi5.step')
if not os.path.exists(PI):
    with zipfile.ZipFile(os.path.join(VEND, 'RaspberryPi5-step.zip')) as z:
        n = [x for x in z.namelist() if x.lower().endswith('.step')][0]
        with open(PI, 'wb') as f:
            f.write(z.read(n))
TOF = 'Pololu_VL53L1X_carrier.step'
PARTS = [
    ('RaspberryPi5.step', 'Raspberry Pi 5 (vendor model, bought part)',
     ((1, 0, 0), (0, -1, 0), (0, 0, 1)), (29.98, 206.0, 60.0),
     [('RPi5 board (dummy', ('Raspberry Pi 5 board',))]),
    (TOF, 'ToF VL53L1X front L x39 Pololu (vendor model, bought part)',
     ((0, 1, 0), (0, 0, -1), (1, 0, 0)), (30.11, 6.42, 29.15),
     [('Skirt parts (dummy)', ('ToF VL53L1X front x39',))]),
    (TOF, 'ToF VL53L1X front R x211 Pololu (vendor model, bought part)',
     ((0, 1, 0), (0, 0, -1), (1, 0, 0)), (202.11, 6.42, 29.15),
     [('Skirt parts (dummy)', ('ToF VL53L1X front x211',))]),
    (TOF, 'ToF VL53L1X side R y168 Pololu (vendor model, bought part)',
     ((0, 0, 1), (0, 1, 0), (1, 0, 0)), (220.98, 159.11, 11.15),
     [('Skirt parts (dummy)', ('ToF VL53L1X side RIGHT',))]),
    (TOF, 'ToF VL53L1X side L y168 Pololu (vendor model, bought part)',
     ((0, 0, -1), (0, -1, 0), (1, 0, 0)), (29.02, 176.89, 11.15),
     [('Skirt parts (dummy)', ('ToF VL53L1X side LEFT',))]),
]
MIN_DIM = {'RaspberryPi5.step': 0.2}   # cm: ทิ้ง body ที่ทุกด้าน < 2 mm
design = adsk.fusion.Design.cast(app.activeProduct)
if design is None:
    raise RuntimeError('เอกสารที่เปิดอยู่ไม่ใช่แบบหุ่น (Design): ไม่ทำอะไร')
root = design.rootComponent
tl = design.timeline
tbm = adsk.fusion.TemporaryBRepManager.get()
INT = adsk.fusion.BooleanTypes.IntersectionBooleanType
ap = design.appearances.itemByName('AD stand-in (not a made part)')

def fmat(R, t):
    S = (1, -1, 1)
    m = adsk.core.Matrix3D.create()
    a = []
    for i in range(3):
        a += [S[i] * R[i][0], S[i] * R[i][1], S[i] * R[i][2], S[i] * t[i] / 10.0]
    m.setWithArray(a + [0, 0, 0, 1])
    return m
def det(R):
    return (R[0][0] * (R[1][1] * R[2][2] - R[1][2] * R[2][1]) - R[0][1] * (R[1][0] * R[2][2] - R[1][2] * R[2][0])
            + R[0][2] * (R[1][0] * R[2][1] - R[1][1] * R[2][0]))
def world_bodies(skip_prefix=()):
    out = []
    for o in root.allOccurrences:
        if o.component.name.startswith('Wiring') or any(o.fullPathName.startswith(p) for p in skip_prefix):
            continue
        for j in range(o.component.bRepBodies.count):
            b = o.component.bRepBodies.item(j)
            if not b.isSolid:
                continue
            t = tbm.copy(b)
            tbm.transform(t, o.transform2)
            out.append((o.fullPathName, o.component.name + ' / ' + b.name, t))
    return out
def mm_bb(bb):
    return 'x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (bb.minPoint.x * 10, bb.maxPoint.x * 10, -bb.maxPoint.y * 10, -bb.minPoint.y * 10, bb.minPoint.z * 10, bb.maxPoint.z * 10)

if design.attributes.itemByName('autoDrommate', TAG):
    print('ทำไปแล้ว (ข้าม)')
else:
    start = tl.markerPosition
    try:
        im = app.importManager
        new_occ = []
        for (fn, name, R, t, drops) in PARTS:
            if abs(det(R) + 1) > 1e-9:
                raise RuntimeError('%s: Rw ต้อง det −1 (ได้ %s)' % (fn, det(R)))
            p = os.path.join(VEND, fn)
            if not os.path.exists(p):
                raise RuntimeError('ไม่พบไฟล์ ' + p)
            before = set(o.entityToken for o in root.occurrences)
            opt = im.createSTEPImportOptions(p)
            opt.isViewFit = False
            im.importToTarget(opt, root)
            new = [o for o in root.occurrences if o.entityToken not in before]
            if len(new) != 1:
                raise RuntimeError('%s: ได้ occurrence ใหม่ %d อัน' % (fn, len(new)))
            o = new[0]
            M = fmat(R, t)
            temps = []
            for oo in [o] + [x for x in root.allOccurrences if x.fullPathName.startswith(o.fullPathName + '+')]:
                c = oo.component
                for j in range(c.bRepBodies.count):
                    b = c.bRepBodies.item(j)
                    if not b.isSolid:
                        continue
                    k = b.boundingBox
                    md = MIN_DIM.get(fn, 0)
                    if md and max(k.maxPoint.x - k.minPoint.x, k.maxPoint.y - k.minPoint.y, k.maxPoint.z - k.minPoint.z) < md:
                        continue
                    tb = tbm.copy(b)
                    if oo != o:
                        tbm.transform(tb, oo.transform2)
                    tbm.transform(tb, M)
                    temps.append((b.name, tb))
            o.deleteMe()
            no = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
            nc = no.component
            nc.name = name
            bf = nc.features.baseFeatures.add()
            bf.startEdit()
            try:
                short = name.split(' (')[0]
                for k, (bn, tb) in enumerate(temps):
                    nc.bRepBodies.add(tb, bf).name = '%s - %s %d' % (short, bn, k)
            finally:
                bf.finishEdit()
            if ap:
                for j in range(nc.bRepBodies.count):
                    try:
                        nc.bRepBodies.item(j).appearance = ap
                    except Exception:
                        pass
            new_occ.append(no)
            bb = nc.bRepBodies.item(0).boundingBox.copy()
            for j in range(1, nc.bRepBodies.count):
                bb.combine(nc.bRepBodies.item(j).boundingBox)
            print('%-52s bodies %3d  %s' % (name, nc.bRepBodies.count, mm_bb(bb)))
            for (cpre, bpre) in drops:
                dc = None
                for x in root.allOccurrences:
                    if x.component.name.startswith(cpre):
                        dc = x.component
                        break
                if dc is None:
                    raise RuntimeError('ไม่พบ component dummy ' + cpre)
                rm = [dc.bRepBodies.item(i) for i in range(dc.bRepBodies.count) if dc.bRepBodies.item(i).name.startswith(bpre)]
                if len(rm) != len(bpre):
                    raise RuntimeError('%s: พบ dummy %d ชิ้น คาด %d' % (cpre, len(rm), len(bpre)))
                for b in rm:
                    dc.features.removeFeatures.add(b)
                print('   ลบ dummy: %s' % ', '.join(bpre))
        for o in new_occ:
            try:
                o.isGrounded = True
            except Exception:
                pass
        # --- ตรวจชน: ชิ้นใหม่ กับทุกชิ้นอื่น
        hits = []
        allw = world_bodies()
        for o in new_occ:
            mine = [w for w in allw if w[0] == o.fullPathName or w[0].startswith(o.fullPathName + '+')]
            others = [w for w in allw if not (w[0] == o.fullPathName or w[0].startswith(o.fullPathName + '+'))]
            for (_, n1, t1) in mine:
                for (_, n2, t2) in others:
                    if not t1.boundingBox.intersects(t2.boundingBox):
                        continue
                    x = tbm.copy(t1)
                    try:
                        tbm.booleanOperation(x, tbm.copy(t2), INT)
                        v = x.volume * 1000
                        if v > 1.0:
                            hits.append('%s x %s: %.1f mm3' % (n1, n2, v))
                    except Exception:
                        pass
        print('ชน: %s' % (hits if hits else 'ไม่มี'))
        if hits:
            raise RuntimeError('มีชิ้นชนกัน: ย้อนกลับ ไม่ save')
        design.attributes.add('autoDrommate', TAG, '1')
        app.activeDocument.save('autoDrommate: vendor models Pi 5 + VL53L1X x4 replace dummies (147)')
        print('saved')
    except Exception:
        print('[ERROR]\n' + traceback.format_exc())
        try:
            tl.markerPosition = start
            tl.deleteAllAfterMarker()
            for o in list(root.occurrences):
                if '(vendor model' in o.component.name or '(community model' in o.component.name or o.component.name.endswith('.step') or 'Servo Driver' in o.component.name:
                    o.deleteMe()
            print('[ย้อน timeline กลับ %d แล้ว ไม่ save]' % start)
        except Exception:
            print('[ย้อนไม่สำเร็จ]\n' + traceback.format_exc())
        raise

def P(x, y, z): return adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)
HIDE = ('Cover_Front', 'Cover_Rear', 'Face_Plate', 'Eye_', 'Fan_Cover', 'Stripe_', 'Front_Grille', 'Fender_')
hidden = []
for o in root.occurrences:
    if any(o.component.name.startswith(k) for k in HIDE) and o.isLightBulbOn:
        o.isLightBulbOn = False
        hidden.append(o)
vp = app.activeViewport
try:
    for tag, tgt, eye in (('deck', P(125, 120, 60), P(-40, -90, 260)), ('pantilt', P(125, 79, 180), P(20, -60, 260)),
                          ('low', P(125, 150, 15), P(-10, 330, 160))):
        cam = vp.camera
        cam.target = tgt
        cam.eye = eye
        cam.upVector = adsk.core.Vector3D.create(0, 0, 1)
        cam.isFitView = False
        try:
            cam.viewExtents = 18.0
        except Exception:
            pass
        vp.camera = cam
        vp.refresh()
        adsk.doEvents()
        vp.saveAsImageFile(RESULT_PREFIX + '_%s.png' % tag, 1600, 1000)
        print('ภาพ', tag)
finally:
    for o in hidden:
        o.isLightBulbOn = True
    print('เปิดคืนแล้ว')
