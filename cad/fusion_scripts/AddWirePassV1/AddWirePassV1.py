# autoDrommate — ช่องร้อยสายผ่านชั้นบน v1 (2026-11-20) รันซ้ำได้ (ข้ามถ้ามี sketch แล้ว)
# เหตุผล: ชั้นบนเต็มพื้นที่ (x 25-225, y 10-245) ไม่มีที่ให้สายจากชั้นล่างขึ้นมาหา ESP32/buck/Pi  (เอกสาร 13)
# ตำแหน่งผ่านการตรวจใน Fusion (job 104): บนชั้นว่างทุกช่อง (ขยายขอบ 3 mm), ใต้ชั้น:
#   W1 กลาง  x 112-138 y 98-112 : 6 V MDD3A, PWM 4, encoder 2x4, IMU I2C (ใต้ชั้นมีแค่ IMU 2.5 %)
#   W2 ท้าย  x 140-170 y 229-239: สายแบตหลัง XT60 ขึ้นไปฟิวส์/สวิตช์ (ใต้ชั้น = พื้น B + caster นิดเดียว)
#   W3 หน้าขวา x 190-208 y 83-93 : ToF 4 ตัว + N20 (เลื่อนมาหน้า 3 mm จากรอบตรวจ เพื่อห่างมอเตอร์ GA370 ที่ y ≥ ~97)
# มุมโค้ง R3 (ลดความเค้นมุม + ไม่บาดฉนวน)
import traceback
import adsk.core
import adsk.fusion

PASSES = {'Deck_Front': [(112.0, 98.0, 138.0, 112.0), (190.0, 83.0, 208.0, 93.0)],
          'Deck_Rear': [(140.0, 229.0, 170.0, 239.0)]}
R = 3.0
Z_START, DEPTH = 44.0, 10.0   # ตัดทะลุทั้งความหนา (ชั้น z 45-49, ช่วงซ้อน z ถึง 52)
SK = 'wire pass v1'


def M(x, y, z):
    return adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)


def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        design = adsk.fusion.Design.cast(app.activeProduct)
        root = design.rootComponent
        VR = adsk.core.ValueInput.createByReal
        POS = adsk.fusion.ExtentDirections.PositiveExtentDirection
        CUT = adsk.fusion.FeatureOperations.CutFeatureOperation
        msg = []

        def find_body(name):
            for occ in root.allOccurrences:
                b = occ.component.bRepBodies.itemByName(name)
                if b:
                    return occ.component, b
            raise RuntimeError('ไม่พบ ' + name)

        for bname, rects in PASSES.items():
            c, b = find_body(bname)
            if c.sketches.itemByName(SK) is not None:
                msg.append('%s: ทำไปแล้ว (ข้าม)' % bname)
                continue
            v0 = b.volume
            pi = c.constructionPlanes.createInput()
            pi.setByOffset(c.xYConstructionPlane, VR(Z_START / 10.0))
            sk = c.sketches.add(c.constructionPlanes.add(pi))
            sk.name = SK
            L = sk.sketchCurves.sketchLines
            A = sk.sketchCurves.sketchArcs
            P = lambda x, y: sk.modelToSketchSpace(M(x, y, Z_START))
            for (x0, y0, x1, y1) in rects:
                L.addByTwoPoints(P(x0 + R, y0), P(x1 - R, y0))
                L.addByTwoPoints(P(x1, y0 + R), P(x1, y1 - R))
                L.addByTwoPoints(P(x1 - R, y1), P(x0 + R, y1))
                L.addByTwoPoints(P(x0, y1 - R), P(x0, y0 + R))
                k = R * (1 - 0.70710678)
                # มุมโค้ง 3 จุด: ปลายเส้นข้าง → จุด 45° → ปลายเส้นถัดไป (กำหนดแน่นอน ไม่ขึ้นกับทิศ sketch)
                A.addByThreePoints(P(x0, y0 + R), P(x0 + k, y0 + k), P(x0 + R, y0))
                A.addByThreePoints(P(x1 - R, y0), P(x1 - k, y0 + k), P(x1, y0 + R))
                A.addByThreePoints(P(x1, y1 - R), P(x1 - k, y1 - k), P(x1 - R, y1))
                A.addByThreePoints(P(x0 + R, y1), P(x0 + k, y1 - k), P(x0, y1 - R))
            col = adsk.core.ObjectCollection.create()
            for i in range(sk.profiles.count):
                col.add(sk.profiles.item(i))
            if col.count != len(rects):
                raise RuntimeError('%s: profile %d ไม่เท่าจำนวนช่อง %d' % (bname, col.count, len(rects)))
            ei = c.features.extrudeFeatures.createInput(col, CUT)
            ei.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(VR(DEPTH / 10.0)), POS)
            ei.participantBodies = [b]
            c.features.extrudeFeatures.add(ei)
            try:
                b2 = c.bRepBodies.itemByName(bname)
                msg.append('%s: เจาะ %d ช่อง, เนื้อลด %.0f mm3' % (bname, len(rects), (v0 - b2.volume) * 1000.0))
            except Exception:
                msg.append('%s: เจาะ %d ช่อง' % (bname, len(rects)))
        globals()['LAST_MSG'] = '\n'.join(msg)
        if not globals().get('BRIDGE'):
            ui.messageBox('ช่องร้อยสาย v1\n' + '\n'.join(msg))
    except Exception:
        if globals().get('BRIDGE'):
            raise
        if ui:
            ui.messageBox('ผิดพลาด:\n{}'.format(traceback.format_exc()))
