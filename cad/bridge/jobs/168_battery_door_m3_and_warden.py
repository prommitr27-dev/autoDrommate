# งาน 168 (2026-11-26, รอบ 3: ตัวอักษรสูง 10, บ่าเริ่ม z 20 และตัดหลบ Floor_B, ผิวในฝาแบต 246): (1) ฝาแบตเลิกใช้แม่เหล็ก → สกรูมือหมุน M3 แกะง่ายไม่ต้องใช้เครื่องมือ (Joo: "เปลี่ยนเป็น M3 แต่ทำให้มันแกะง่ายหน่อย")
#                        (2) ชื่อหุ่น "WARDEN" บนแผ่นปิดล้อซ้าย/ขวา (Joo เลือกชื่อ)
# (1) แม่เหล็กเดิม Ø6x3 ที่ x 45 / 212 z 30: หลุมในฝาแบต (y 246–249.1) + หลุมในบ่ารับ (y 242.9–246)
#     อุดหลุมทั้งหมด; บ่ารับหนาขึ้นไปด้านใน 4.4 (y 238–242.4, กว้างเท่าบ่าเดิม x ±5); รู Ø3.2 ทะลุฝา + บ่า;
#     ช่องหย่อนน็อต M3 (กว้าง 5.8 หนา 2.6) เปิดจากบนบ่า y 241.0–243.6 ลงถึง z 26.8 → ชั้นบนปิดด้านบน น็อตจึงค้างในช่องตลอด (ใส่ตอนประกอบก่อนวางชั้นบน)
#     สกรูมือหมุน M3x10 หัวกลมลายนูน (knurled thumb screw) [หัว ~Ø12 สูง ~6 สมมติ] หมุนด้วยนิ้ว 2 ตัว
# (2) ตัวอักษรจม 0.6 บนผิวนอกแผ่นปิดล้อ (หนา 1.6) สูง 12 ศูนย์ (y 110, z 46) อ่านจากด้านนอกทั้งสองข้าง
#     ใช้จม ไม่ใช้นูน: ซุ้มพิมพ์เอาแผ่นข้างลงเตียง ผิวนอกคือผิวติดเตียง ตัวนูนพิมพ์ไม่ได้ถ้าไม่ใช้ support (ตัวจมพิมพ์ได้ ทาสีในร่องได้)
# ตรวจชน > 1 mm3 = ย้อนกลับ ไม่ save
import math, traceback
TAG = 'battery_door_m3_and_warden_v1'
MAGX, MAGZ, MAGD = (45.0, 212.0), 30.0, 6.2
TEXT, TH, TDEPTH, TY, TZ = 'WARDEN', 1.0, 0.06, 110.0, 44.0   # cm, cm, mm→cm (0.6 mm), robot mm
design = adsk.fusion.Design.cast(app.activeProduct)
if design is None:
    raise RuntimeError('ยังไม่ได้เปิดแบบหุ่น')
root = design.rootComponent
tl = design.timeline
tbm = adsk.fusion.TemporaryBRepManager.get()
UNI = adsk.fusion.BooleanTypes.UnionBooleanType
DIF = adsk.fusion.BooleanTypes.DifferenceBooleanType
INT = adsk.fusion.BooleanTypes.IntersectionBooleanType
M = lambda x, y, z: adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)
V = adsk.core.Vector3D.create
def box(x0, y0, z0, x1, y1, z1):
    return tbm.createBox(adsk.core.OrientedBoundingBox3D.create(M((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), V(1, 0, 0), V(0, 1, 0),
                                                                abs(x1 - x0) / 10.0, abs(y1 - y0) / 10.0, abs(z1 - z0) / 10.0))
def ycyl(x, y0, y1, z, d):
    return tbm.createCylinderOrCone(M(x, y0, z), d / 20.0, M(x, y1, z), d / 20.0)
def mm_bb(bb):
    return 'x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (bb.minPoint.x * 10, bb.maxPoint.x * 10, -bb.maxPoint.y * 10, -bb.minPoint.y * 10, bb.minPoint.z * 10, bb.maxPoint.z * 10)
def bodies_at(x, y0, y1, z):
    out = []
    for o in root.allOccurrences:
        for j in range(o.component.bRepBodies.count):
            b = o.component.bRepBodies.item(j)
            if not b.isSolid or 'dummy' in o.component.name.lower():
                continue
            rod = ycyl(x, y0, y1, z, 0.2)
            if not rod.boundingBox.intersects(b.boundingBox):
                continue
            tbm.booleanOperation(rod, tbm.copy(b), INT)
            if rod.lumps.count:
                segs = [(-rod.lumps.item(i).boundingBox.maxPoint.y * 10, -rod.lumps.item(i).boundingBox.minPoint.y * 10) for i in range(rod.lumps.count)]
                out.append((o, o.component, b, segs))
    return out
def replace(c, old, tmp):
    nm, ap, mat = old.name, old.appearance, old.material
    bf = c.features.baseFeatures.add()
    bf.startEdit()
    try:
        c.bRepBodies.add(tmp, bf)
    finally:
        bf.finishEdit()
    nb = bf.bodies.item(bf.bodies.count - 1)
    c.features.removeFeatures.add(old)
    nb.name = nm
    try:
        nb.appearance, nb.material = ap, mat
    except Exception:
        pass
    return nb
if design.attributes.itemByName('autoDrommate', TAG):
    print('ทำไปแล้ว (ข้าม)')
else:
    start = tl.markerPosition
    try:
        edits, dums = {}, []
        def tmp_of(c, b):
            k = b.entityToken
            if k not in edits:
                edits[k] = (c, b, tbm.copy(b))
            return edits[k][2]
        # ---------- (1) ฝาแบต ----------
        for x in MAGX:
            found = bodies_at(x, 230.0, 252.0, MAGZ)
            for o, c, b, segs in found:
                print('  x%.0f z%.0f: %s %s' % (x, MAGZ, b.name, ['%.1f..%.1f' % s for s in segs]))
            door = [f for f in found if f[2].name == 'Battery_Door']
            if not door:
                raise RuntimeError('ไม่พบฝาแบตที่ x %.0f' % x)
            dseg = door[0][3]
            d0 = 246.0   # ผิวในฝาแบต (หลุมแม่เหล็กเป็นช่องว่าง แท่งจึงเห็นแค่ 249.1–250)
            d1 = max(s[1] for s in dseg)
            shoulder = [f for f in found if f[2].name != 'Battery_Door' and any(s[1] > 242.0 and s[0] < 246.5 for s in f[3])]
            if not shoulder:
                raise RuntimeError('ไม่พบบ่ารับที่ x %.0f' % x)
            so, sc, sb, sseg = shoulder[0]
            print('  ฝาแบต y %.1f..%.1f, บ่า %s' % (d0, d1, sb.name))
            td = tmp_of(door[0][1], door[0][2])
            tbm.booleanOperation(td, ycyl(x, d0 - 0.05, 249.2, MAGZ, MAGD + 0.2), UNI)
            ts = tmp_of(sc, sb)
            tbm.booleanOperation(ts, ycyl(x, 242.8, 246.0, MAGZ, MAGD + 0.2), UNI)
            extb = box(x - 5.0, 238.0, 20.0, x + 5.0, 242.5, 50.0)
            for o_ in root.allOccurrences:
                fbb = o_.component.bRepBodies.itemByName('Floor_B')
                if fbb:
                    tbm.booleanOperation(extb, tbm.copy(fbb), DIF)   # หลบผนัง/ราวของพื้น B
            tbm.booleanOperation(ts, extb, UNI)
            tbm.booleanOperation(td, ycyl(x, d0 - 1.0, d1 + 1.0, MAGZ, 3.2), DIF)
            tbm.booleanOperation(ts, ycyl(x, 237.0, 247.0, MAGZ, 3.2), DIF)
            tbm.booleanOperation(ts, box(x - 2.9, 241.0, MAGZ - 3.2, x + 2.9, 243.6, 50.5), DIF)
            dums.append(('M3x10 knurled thumb screw head D12x6 [assumed] battery door x%.0f' % x, ycyl(x, d1, d1 + 6.0, MAGZ, 12.0)))
            dums.append(('M3x10 thumb screw shank D3 battery door x%.0f' % x, ycyl(x, d1 - 10.0, d1, MAGZ, 3.0)))
            dums.append(('M3 hex nut [ISO 4032, round approx] captive in shoulder x%.0f' % x, ycyl(x, 241.1, 243.5, MAGZ, 5.5)))
        # ---------- (2) WARDEN ----------
        scr = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        scr.component.name = 'scratch text (deleted)'
        sk = scr.component.sketches.add(scr.component.xYConstructionPlane)
        ti = sk.sketchTexts.createInput2(TEXT, TH)
        try:
            ti.fontName = 'Arial Black'
        except Exception:
            pass
        ti.setAsMultiLine(adsk.core.Point3D.create(-5.0, -0.8, 0), adsk.core.Point3D.create(5.0, 0.8, 0),
                          adsk.core.HorizontalAlignments.CenterHorizontalAlignment, adsk.core.VerticalAlignments.MiddleVerticalAlignment, 0)
        st = sk.sketchTexts.add(ti)
        ex = scr.component.features.extrudeFeatures.addSimple(st, adsk.core.ValueInput.createByReal(TDEPTH), adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
        tt = None
        for i in range(ex.bodies.count):
            b = tbm.copy(ex.bodies.item(i))
            if tt is None:
                tt = b
            else:
                tbm.booleanOperation(tt, b, UNI)
        tb = tt.boundingBox
        print('ข้อความ %s กว้าง %.1f สูง %.1f mm' % (TEXT, (tb.maxPoint.x - tb.minPoint.x) * 10, (tb.maxPoint.y - tb.minPoint.y) * 10))
        scr.deleteMe()
        for (fn, xf, dY, nX) in (('Fender_L', -1.2, 1.0, 1.0), ('Fender_R', 251.2, -1.0, -1.0)):
            # sketch X → ทิศอ่าน (Fusion ±Y), sketch Y → +Z, sketch Z (ทิศจมเข้า) → Fusion ±X
            m = adsk.core.Matrix3D.create()
            m.setWithCoordinateSystem(M(xf, TY, TZ), V(0, dY, 0), V(0, 0, 1), V(nX, 0, 0))
            t = tbm.copy(tt)
            tbm.transform(t, m)
            fb = None
            for o in root.allOccurrences:
                if o.component.bRepBodies.itemByName(fn):
                    fc, fb = o.component, o.component.bRepBodies.itemByName(fn)
            tf = tmp_of(fc, fb)
            print('  %s ตัวอักษร %s' % (fn, mm_bb(t.boundingBox)))
            tbm.booleanOperation(tf, t, DIF)
        for k, (c, b, t) in edits.items():
            if t.lumps.count != 1:
                raise RuntimeError('%s ได้ %d ก้อน' % (b.name, t.lumps.count))
            v0 = b.volume * 1000
            nb = replace(c, b, t)
            print('%s: %.0f → %.0f mm3' % (nb.name, v0, nb.volume * 1000))
        # ลบชิ้นจำลองแม่เหล็กฝาแบต
        for o in root.allOccurrences:
            c = o.component
            for i in range(c.bRepBodies.count - 1, -1, -1):
                b = c.bRepBodies.item(i)
                if b.name.startswith(('magnet door', 'magnet skirt')):
                    print('ลบ dummy ' + b.name)
                    c.features.removeFeatures.add(b)
        docc = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        docc.component.name = 'Battery door fasteners (dummy)'
        bf = docc.component.features.baseFeatures.add()
        bf.startEdit()
        try:
            for nm, t in dums:
                docc.component.bRepBodies.add(t, bf).name = nm
        finally:
            bf.finishEdit()
        sap = design.appearances.itemByName('AD stand-in (not a made part)')
        for i in range(bf.bodies.count):
            if sap:
                bf.bodies.item(i).appearance = sap
        try:
            docc.isGrounded = True
        except Exception:
            pass
        dn = set(n for n, _ in dums)
        hard = []
        newsh = [(b.name, tbm.copy(b)) for k, (c, b0, t) in edits.items() for b in [None] if False]
        for nm, ta in dums:
            for o in root.allOccurrences:
                for j in range(o.bRepBodies.count):
                    ob = o.bRepBodies.item(j)
                    if not ob.isSolid or ob.name in dn or not ta.boundingBox.intersects(ob.boundingBox):
                        continue
                    a = tbm.copy(ta)
                    tbm.booleanOperation(a, tbm.copy(ob), INT)
                    v = a.volume * 1000
                    if v > 1.0:
                        hard.append('%s x %s/%s: %.1f mm3' % (nm, o.component.name, ob.name, v))
        # บ่าที่หนาขึ้น ชนอะไรไหม
        for x in MAGX:
            ext = box(x - 5.0, 238.0, 20.0, x + 5.0, 242.4, 50.0)
            for o in root.allOccurrences:
                for j in range(o.bRepBodies.count):
                    ob = o.bRepBodies.item(j)
                    if not ob.isSolid or ob.name in dn or ob.name.startswith('Skirt_') or ob.name == 'Floor_B' or not ext.boundingBox.intersects(ob.boundingBox):
                        continue
                    a = tbm.copy(ext)
                    tbm.booleanOperation(a, tbm.copy(ob), INT)
                    v = a.volume * 1000
                    if v > 1.0:
                        hard.append('บ่าใหม่ x%.0f x %s/%s: %.1f mm3' % (x, o.component.name, ob.name, v))
        print('ชน: %s' % (hard if hard else 'ไม่มี'))
        if hard:
            raise RuntimeError('ชน: ย้อนกลับ ไม่ save')
        design.attributes.add('autoDrommate', TAG, '1')
        app.activeDocument.save('autoDrommate: battery door M3 thumb screws (no magnets), WARDEN on wheel covers (168)')
        print('saved')
    except Exception:
        print(traceback.format_exc())
        try:
            if tl.markerPosition > start:
                tl.markerPosition = start
                tl.deleteAllAfterMarker()
                print('[ย้อน timeline กลับ %d แล้ว ไม่ save]' % start)
        except Exception:
            print('[ย้อนไม่สำเร็จ] ' + traceback.format_exc().splitlines()[-1])
    for nm, tgt, eye in (('left', (12, 110, 40), (-220, 60, 90)), ('rear', (125, 245, 30), (160, 450, 120))):
        try:
            vp = app.activeViewport
            cam = vp.camera
            cam.target = M(*tgt)
            cam.eye = M(*eye)
            cam.upVector = V(0, 0, 1)
            cam.isSmoothTransition = False
            vp.camera = cam
            vp.refresh()
            vp.saveAsImageFile(RESULT_PREFIX + '_%s.png' % nm, 1600, 1000)
        except Exception:
            print('[ภาพไม่ได้] ' + traceback.format_exc().splitlines()[-1])
