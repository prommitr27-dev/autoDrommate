# งาน 169 (2026-11-26): แก้ตัวอักษร WARDEN บนแผ่นปิดล้อ (งาน 168) ที่กลับด้าน (อ่านจากด้านนอกเป็นตัวกระจก)
# สาเหตุ: งาน 168 ให้แกน Z ของ sketch ชี้เข้าแผ่น → มองจากนอกเห็นด้านหลังตัวอักษร
# แก้: เติมร่องเดิมคืน (ข้อความเดียวกัน วางแบบเดิม) แล้วตัดใหม่ด้วยแกน Z ชี้ออกนอก (sketch X = ทิศขวาของคนมองจากนอก)
#   ซ้าย: คนยืนฝั่ง −x มอง +x → ขวามือ = ท้ายหุ่น (Fusion −Y); ขวา: คนยืนฝั่ง +x → ขวามือ = หน้าหุ่น (Fusion +Y)
import traceback
TAG = 'fix_warden_mirror_v1'
TEXT, TH, TDEPTH, TY, TZ = 'WARDEN', 1.0, 0.06, 110.0, 44.0
design = adsk.fusion.Design.cast(app.activeProduct)
root = design.rootComponent
tl = design.timeline
tbm = adsk.fusion.TemporaryBRepManager.get()
UNI = adsk.fusion.BooleanTypes.UnionBooleanType
DIF = adsk.fusion.BooleanTypes.DifferenceBooleanType
M = lambda x, y, z: adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)
V = adsk.core.Vector3D.create
if not design.attributes.itemByName('autoDrommate', 'battery_door_m3_and_warden_v1'):
    raise RuntimeError('ยังไม่มีงาน 168: ไม่ทำ')
if design.attributes.itemByName('autoDrommate', TAG):
    print('ทำไปแล้ว (ข้าม)')
else:
    start = tl.markerPosition
    try:
        scr = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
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
        scr.deleteMe()
        # (fender, x ผิวนอก, การวางแบบงาน 168 (X, Z), การวางใหม่ (origin x, X, Z))
        for (fn, xf, oldX, oldZ, newO, newX, newZ) in (
                ('Fender_L', -1.2, V(0, 1, 0), V(1, 0, 0), -0.6, V(0, -1, 0), V(-1, 0, 0)),
                ('Fender_R', 251.2, V(0, -1, 0), V(-1, 0, 0), 250.6, V(0, 1, 0), V(1, 0, 0))):
            fc = fb = None
            for o in root.allOccurrences:
                b = o.component.bRepBodies.itemByName(fn)
                if b:
                    fc, fb = o.component, b
            t = tbm.copy(fb)
            m0 = adsk.core.Matrix3D.create()
            m0.setWithCoordinateSystem(M(xf, TY, TZ), oldX, V(0, 0, 1), oldZ)
            fill = tbm.copy(tt)
            tbm.transform(fill, m0)
            tbm.booleanOperation(t, fill, UNI)
            m1 = adsk.core.Matrix3D.create()
            m1.setWithCoordinateSystem(M(newO, TY, TZ), newX, V(0, 0, 1), newZ)
            cut = tbm.copy(tt)
            tbm.transform(cut, m1)
            bb = cut.boundingBox
            print('%s ร่องใหม่ x %.2f..%.2f' % (fn, bb.minPoint.x * 10, bb.maxPoint.x * 10))
            tbm.booleanOperation(t, cut, DIF)
            if t.lumps.count != 1:
                raise RuntimeError('%s ได้ %d ก้อน' % (fn, t.lumps.count))
            nm, ap, mat, v0 = fb.name, fb.appearance, fb.material, fb.volume * 1000
            bf = fc.features.baseFeatures.add()
            bf.startEdit()
            try:
                fc.bRepBodies.add(t, bf)
            finally:
                bf.finishEdit()
            nb = bf.bodies.item(bf.bodies.count - 1)
            fc.features.removeFeatures.add(fb)
            nb.name = nm
            try:
                nb.appearance, nb.material = ap, mat
            except Exception:
                pass
            print('%s: %.0f → %.0f mm3 (ต้องเท่าเดิม)' % (nm, v0, nb.volume * 1000))
        design.attributes.add('autoDrommate', TAG, '1')
        app.activeDocument.save('autoDrommate: WARDEN text un-mirrored on wheel covers (169)')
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
    for nm, tgt, eye in (('left', (0, 110, 44), (-160, 110, 44)), ('right', (250, 110, 44), (410, 110, 44))):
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
