# งาน 146 (2026-11-26, แก้จาก 145: ยก C1 dummy 0.6 mm ให้ลอยเหนือชิ้น SMD บนบอร์ดจริง (ชน 2.2 mm3), พิมพ์ bbox จาก body; เดิมจาก 143/144: ตั้ง transform2 ไม่ติด, Move feature ไม่รับ occurrence → นำเข้าแล้วคัดลอกทุก body เป็น temp BRep
#   ใส่ transform เอง ลง component ใหม่ (base feature) แล้วลบชิ้นที่นำเข้าทิ้ง): ใส่โมเดลจริง (STEP ผู้ผลิต/ชุมชน) แทน dummy 5 ชิ้น (Joo: "ถ้าให้ไปโหลดโมเดลมาใส่แทน dummy ได้มั้ย" → "โหลดได้")
# ไฟล์และที่มา: cad/imports/vendor/SOURCES.md
# วางให้รู/ขอบตรงกับ dummy เดิม (พิกัดหุ่น mm, y กลับทิศกับ Fusion):
#   PCA9685 815: รูตรงเสา (115.47/134.53, 40.06/95.94), ขาเซอร์โวด้านขวา x 130–137.6, ผิวล่าง PCB z 59
#   BNO055 2472: ศูนย์ (125, 112) บนเทปโฟม ผิวล่าง z 11 [ทิศแกน IMU ต้องตรงกับที่ติดจริง]
#   MDD3A: รูตรงเสา (103.39/146.57, 138.71/175.29), ผิวล่าง PCB z 11
#   MG996R pan: ตัวอยู่กลางช่อง SERVO FRAME เดิม (x 125.5, y 79), ใต้หูวางบนกรอบ z 183, แกนหมุนเยื้อง +x 10.5 [ต้องเช็กทิศกับของจริง]
#   พัดลม 40: ที่เดิม x 42–82, y 232.6–242.6, z 60–100
# ลบ body dummy ที่ถูกแทน (เก็บเสา/เทป/C1/ปลั๊กไว้), ชิ้นใหม่สี stand-in ส้ม + ชื่อบอกว่าเป็นอะไร; ตรวจชน > 1 mm3 = ย้อนกลับ ไม่ save
import os, traceback
TAG = 'vendor_models_v1'
VEND = os.path.join(REPO_CAD, 'imports', 'vendor')
# (ไฟล์, ชื่อ component, แถวของ Rw (local mm → หุ่น mm, det = −1), tw mm, [(component dummy, prefix body ที่ลบ)])
PARTS = [
    ('Adafruit_815_PCA9685.step', 'PCA9685 Adafruit 815 (vendor model, bought part)',
     ((0, -1, 0), (-1, 0, 0), (0, 0, 1)), (131.223, 97.21, 59.0),
     [('PCA9685 servo driver', ('PCA9685 board', 'PCA9685 servo headers', 'PCA9685 V+ screw terminal'))]),
    ('Adafruit_2472_BNO055.step', 'BNO055 Adafruit 2472 (vendor model, bought part)',
     ((1, 0, 0), (0, -1, 0), (0, 0, 1)), (111.665, 122.16, 11.0),
     [('IMU BNO055 board', ('BNO055 breakout',))]),
    ('Cytron_MDD3A.step', 'MDD3A Cytron (community model, bought part)',
     ((0, 0, 1), (-1, 0, 0), (0, 1, 0)), (124.98, 157.0, 11.0),
     [('MDD3A (dummy', ('MDD3A motor driver board',))]),
    ('MG996R.step', 'MG996R pan servo (community model, bought part)',
     ((1, 0, 0), (0, 0, -1), (0, -1, 0)), (125.5, 79.0, 154.6),
     [('Old PanTilt parts (dummy)', ('MG996R pan body', 'MG996R pan tab L', 'MG996R pan tab R'))]),
    ('Fan_40x40x10.step', 'Fan 40x40x10 (community model, bought part)',
     ((1, 0, 0), (0, 0, 1), (0, 1, 0)), (42.0, 232.6, 60.0),
     [('Cover parts (dummy)', ('Fan 40x40x10',))]),
]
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
        for x in root.allOccurrences:
            if x.component.name.startswith('PCA9685 servo driver'):
                c1 = [x.component.bRepBodies.item(i) for i in range(x.component.bRepBodies.count) if x.component.bRepBodies.item(i).name.startswith('C1 1000uF')]
                if c1:
                    col = adsk.core.ObjectCollection.create()
                    col.add(c1[0])
                    mi = x.component.features.moveFeatures.createInput2(col)
                    mi.defineAsTranslateXYZ(adsk.core.ValueInput.createByReal(0), adsk.core.ValueInput.createByReal(0), adsk.core.ValueInput.createByReal(0.06), True)
                    x.component.features.moveFeatures.add(mi)
                    print('C1 dummy ยก +0.6 mm (ขายืน เหนือชิ้น SMD)')
                break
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
        app.activeDocument.save('autoDrommate: vendor models PCA9685, BNO055, MDD3A, MG996R, fan 40 replace dummies (146)')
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
