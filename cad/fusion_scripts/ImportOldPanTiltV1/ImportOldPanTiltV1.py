# autoDrommate — นำ Pan-Tilt หุ่นเก่าทั้งชุด (Joo 2026-11-20) เข้าแบบ วางบนหลังคาฝาหน้า v2
# ไฟล์ STEP: cad/reference/old_pantilt_*.step สร้างจาก dormmate-robot/BASE_named.step ด้วย engineering_project/tools/export_old_pantilt.py
#   (หมุน 180° รอบแกนตั้ง + เลื่อน: ศูนย์ฐาน (125, 77), ใต้ฐาน z 110) — ชิ้นพิมพ์ของเดิม ไม่แก้รูปทรง
# ชิ้นจำลองของซื้อ (สีส้ม):
#   MG996R แพน: ตัว 40.7 x 19.7 x 42.9 [สเปก], หูยึด 54 x 2.5 [สมมติ หนา] วางบนขอบบนเฟรม z 178, ตัวห้อยลง 26 [สมมติ: ระยะใต้หู]
#     ศูนย์ (125.5, 79) จากรูหู Ø4 ของเฟรม (ห่าง 50 x 10 [จริง])
#   ชุดเอียง (แขน U + ตัวยึด + MG996R ตัวที่ 2): กล่องประมาณ 60 x 50 x 60 [สมมติ ไม่มีแบบ] ที่ z 199–259
#   Brio OCR 102 x 26.5 x 27 [สเปก] บนชุดเอียง z 259–286 [สมมติ ตำแหน่ง]
# รันซ้ำได้: ลบชิ้น Old PanTilt* เดิมก่อน
import os
import traceback

FILES = [('Old PanTilt SERVO BASE', 'old_pantilt_servo_base.step'), ('Old PanTilt SERVO FRAME', 'old_pantilt_servo_frame.step'),
         ('Old PanTilt BASE COVER A', 'old_pantilt_base_cover_a.step'), ('Old PanTilt BASE COVER B', 'old_pantilt_base_cover_b.step')]
SERVO_C = (125.5, 79.0)
TAB_Z = 178.0


def run(context):
    import adsk.core
    import adsk.fusion
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        design = adsk.fusion.Design.cast(app.activeProduct)
        root = design.rootComponent
        M = lambda x, y, z: adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)
        tb = adsk.fusion.TemporaryBRepManager.get()
        msg = []
        here = os.path.dirname(os.path.realpath(__file__))
        ref = os.path.normpath(os.path.join(here, '..', '..', 'reference'))

        removed = []
        for occ in [o for o in root.occurrences]:
            if occ.component.name.startswith('Old PanTilt'):
                removed.append(occ.component.name)
                occ.deleteMe()
        msg.append('ลบรุ่นก่อน: ' + (', '.join(removed) or '-'))

        im = app.importManager
        for (name, fn) in FILES:
            p = os.path.join(ref, fn)
            if not os.path.exists(p):
                raise RuntimeError('ไม่พบไฟล์ ' + p)
            before = set(o.entityToken for o in root.occurrences)
            opt = im.createSTEPImportOptions(p)
            opt.isViewFit = False
            im.importToTarget(opt, root)
            new = [o for o in root.occurrences if o.entityToken not in before]
            for o in new:
                o.component.name = name
                try:
                    o.isGrounded = True
                except Exception:
                    pass
                vols = sum(o.component.bRepBodies.item(i).volume for i in range(o.component.bRepBodies.count))
                bb = o.boundingBox
                msg.append('%s: %.2f cm3, z %.1f–%.1f mm' % (name, vols, bb.minPoint.z * 10, bb.maxPoint.z * 10))
            if not new:
                msg.append('%s: นำเข้าไม่ได้ occurrence ใหม่' % name)

        def box(x0, y0, z0, x1, y1, z1):
            obb = adsk.core.OrientedBoundingBox3D.create(
                M((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), adsk.core.Vector3D.create(1, 0, 0), adsk.core.Vector3D.create(0, 1, 0),
                abs(x1 - x0) / 10.0, abs(y1 - y0) / 10.0, abs(z1 - z0) / 10.0)
            return tb.createBox(obb)

        cx, cy = SERVO_C
        dummies = [('MG996R pan body 40.7x19.7x42.9', box(cx - 20.35, cy - 9.85, TAB_Z - 26.0, cx + 20.35, cy + 9.85, TAB_Z - 26.0 + 42.9)),
                   ('MG996R pan tab L [assumed 2.5 thick]', box(cx - 27.0, cy - 9.85, TAB_Z, cx - 20.35, cy + 9.85, TAB_Z + 2.5)),
                   ('MG996R pan tab R [assumed 2.5 thick]', box(cx + 20.35, cy - 9.85, TAB_Z, cx + 27.0, cy + 9.85, TAB_Z + 2.5)),
                   ('Tilt group envelope 60x50x64 [assumed]', box(cx - 30.0, cy - 25.0, TAB_Z - 26.0 + 42.9, cx + 30.0, cy + 25.0, 259.0)),
                   ('Brio OCR 102x26.5x27 [assumed position]', box(cx - 51.0, cy - 13.25, 259.0, cx + 51.0, cy + 13.25, 286.0))]
        occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        c = occ.component
        c.name = 'Old PanTilt parts (dummy)'
        bf = c.features.baseFeatures.add()
        bf.startEdit()
        try:
            for (n, s) in dummies:
                c.bRepBodies.add(s, bf).name = n
        finally:
            bf.finishEdit()
        try:
            occ.isGrounded = True
        except Exception:
            pass
        try:
            design.activateRootComponent()
        except Exception:
            pass
        if not globals().get('BRIDGE'):
            ui.messageBox('นำ Pan-Tilt หุ่นเก่าเข้าแล้ว\n' + '\n'.join(msg))
        globals()['LAST_MSG'] = '\n'.join(msg)
    except Exception:
        if globals().get('BRIDGE'):
            raise
        if ui:
            ui.messageBox('ผิดพลาด:\n{}'.format(traceback.format_exc()))
