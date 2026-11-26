# งาน 164 (2026-11-26): แก้รูยึดซุ้มล้อไม่ตรง (Joo: "รูน็อตของซุ้มล้อไม่ตรงเลย")
# สาเหตุ (งาน 163): งาน 160 เจาะรูใหม่ที่ z 74 (y 100 / 122) แต่ไม่ได้อุดรูเดิมในผนังฝาที่ z 72 (y 100 / 120)
#   → ผนังฝาเป็นรูยาว (y 100: z 70.4–75.6) และรูเลข 8 (y 120/122); ในแท่นซุ้มยังมีโพรงรู heat-set เหลือ x 21.5–21.9 / 228–228.5
# แก้: อุดรูเดิมในผนังฝา (เฉพาะช่วงความหนาผนัง) + อุดโพรงในแท่นซุ้ม แล้วเจาะรู Ø3.2 ที่ z 74 ใหม่ให้ตรงกันทั้งซุ้มและฝา
import traceback
TAG = 'fix_fender_holes_v1'
ZN, NEW, OLD, ZO = 74.0, [100.0, 122.0], [100.0, 120.0], 72.0
SIDES = [('Fender_L', 18.0, 26.0, 28.4, (20.5, 26.0)), ('Fender_R', 232.0, 224.0, 221.6, (224.0, 229.5))]
design = adsk.fusion.Design.cast(app.activeProduct)
root = design.rootComponent
tl = design.timeline
tbm = adsk.fusion.TemporaryBRepManager.get()
UNI = adsk.fusion.BooleanTypes.UnionBooleanType
DIF = adsk.fusion.BooleanTypes.DifferenceBooleanType
INT = adsk.fusion.BooleanTypes.IntersectionBooleanType
M = lambda x, y, z: adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)
def xc(x0, x1, y, z, d):
    return tbm.createCylinderOrCone(M(x0, y, z), d / 20.0, M(x1, y, z), d / 20.0)
def find(name):
    for o in root.allOccurrences:
        b = o.component.bRepBodies.itemByName(name)
        if b:
            return o.component, b
    raise RuntimeError('ไม่พบ ' + name)
if design.attributes.itemByName('autoDrommate', TAG):
    print('ทำไปแล้ว (ข้าม)')
else:
    start = tl.markerPosition
    try:
        edits = {}
        def tmp_of(bn):
            if bn not in edits:
                c, b = find(bn)
                edits[bn] = (c, b, tbm.copy(b))
            return edits[bn][2]
        for (fn, pout, cout, cin, (h0, h1)) in SIDES:
            t = tmp_of(fn)
            for y in OLD:
                tbm.booleanOperation(t, xc(h0, h1, y, ZO, 4.8), UNI)
            for cn in ('Cover_Front', 'Cover_Rear'):
                tc = tmp_of(cn)
                c_, b_ = find(cn)
                for y in OLD:
                    plug = xc(min(cout, cin), max(cout, cin), y, ZO, 5.0)
                    # อุดเฉพาะส่วนที่อยู่ในช่วง y ของฝาชิ้นนี้ (รอยต่อ y 120)
                    bb = b_.boundingBox
                    ylo, yhi = -bb.maxPoint.y * 10, -bb.minPoint.y * 10
                    clip = tbm.createBox(adsk.core.OrientedBoundingBox3D.create(M((cout + cin) / 2, (max(ylo, 120.0 if cn == 'Cover_Rear' else ylo) + min(yhi, 120.0 if cn == 'Cover_Front' else yhi)) / 2, ZO),
                                         adsk.core.Vector3D.create(1, 0, 0), adsk.core.Vector3D.create(0, 1, 0), abs(cout - cin) / 10.0,
                                         (min(yhi, 120.0 if cn == 'Cover_Front' else yhi) - max(ylo, 120.0 if cn == 'Cover_Rear' else ylo)) / 10.0, 1.0))
                    tbm.booleanOperation(plug, clip, INT)
                    tbm.booleanOperation(tc, plug, UNI)
            for y in NEW:
                tbm.booleanOperation(t, xc(pout + (-1 if pout < 125 else 1), cout + (0.5 if pout < 125 else -0.5), y, ZN, 3.2), DIF)
                for cn in ('Cover_Front', 'Cover_Rear'):
                    tbm.booleanOperation(tmp_of(cn), xc(cout + (-0.5 if pout < 125 else 0.5), cin + (0.5 if pout < 125 else -0.5), y, ZN, 3.2), DIF)
        for bn, (c, b, t) in edits.items():
            if t.lumps.count != 1:
                raise RuntimeError('%s ได้ %d ก้อน' % (bn, t.lumps.count))
            v0 = b.volume * 1000
            nm, ap, mat = b.name, b.appearance, b.material
            bf = c.features.baseFeatures.add()
            bf.startEdit()
            try:
                c.bRepBodies.add(t, bf)
            finally:
                bf.finishEdit()
            nb = bf.bodies.item(bf.bodies.count - 1)
            c.features.removeFeatures.add(b)
            nb.name = nm
            try:
                nb.appearance, nb.material = ap, mat
            except Exception:
                pass
            print('%s: %.0f → %.0f mm3' % (bn, v0, nb.volume * 1000))
        # ตรวจ: แท่งแนว x ที่ศูนย์รูใหม่ต้องโล่ง และที่ z 71 (รูเดิม) ต้องมีเนื้อผนังฝา/ซุ้มเต็ม
        def seg(x0, x1, y, z):
            out = []
            for bn in ('Fender_L', 'Fender_R', 'Cover_Front', 'Cover_Rear'):
                c, b = find(bn)
                rod = xc(x0, x1, y, z, 0.1)
                tbm.booleanOperation(rod, tbm.copy(b), INT)
                for i in range(rod.lumps.count):
                    bb = rod.lumps.item(i).boundingBox
                    out.append('%s %.1f..%.1f' % (bn, bb.minPoint.x * 10, bb.maxPoint.x * 10))
            return '; '.join(out) if out else 'โล่ง'
        bad = []
        for (x0, x1) in ((10.0, 35.0), (215.0, 240.0)):
            for y in NEW:
                s = seg(x0, x1, y, ZN)
                print('ศูนย์รูใหม่ y%.0f z%.0f: %s' % (y, ZN, s))
                if s != 'โล่ง':
                    bad.append(s)
                for dz in (-2.5, 2.5):
                    print('   ข้างรู z%.1f: %s' % (ZN + dz, seg(x0, x1, y, ZN + dz)))
            for y in OLD:
                print('รูเดิม y%.0f z71: %s' % (y, seg(x0, x1, y, 71.0)))
        if bad:
            raise RuntimeError('ศูนย์รูไม่โล่ง: ย้อนกลับ')
        design.attributes.add('autoDrommate', TAG, '1')
        app.activeDocument.save('autoDrommate: fender bolt holes realigned, old holes filled (164)')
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
