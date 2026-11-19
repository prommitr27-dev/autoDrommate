# autoDrommate — แก้ชุดขับแปรง (07 §20): หัวแปลงเสียบในรู Ø5 ของปลายแปรง [Joo ยืนยัน 2026-11-14], ย้าย N20 ชิดแปรง, ถอยผนังตัวรับหัว
# หัวแปลง (ชิ้นพิมพ์จริง Brush_Adapter): แท่ง Ø5.0 ยาว 10 (เดิม Ø4.8 ยาว 10 [โมเดลเก่า]) เสียบในแปรง 8 โผล่ 2
#   รู D สำหรับเพลา N20 Ø3 แบน 2.5 [สเปก N20]: Ø3.2 แบนที่ 2.7 ลึก 8 → ผนังบางสุด 0.9 (2 เส้นของหัว 0.4) พิมพ์ตั้ง
# N20: หน้าเกียร์ x 204 (เพลา 10 [สเปก] = ในหัวแปลง 8 + เผื่อ 2), ตัว x 204–230 → ยื่นเลยขอบพื้น 5 (เดิม 11)
# ตัวรับหัว v2 (Joo 2026-11-14: v1 ใหญ่ไป ให้เทียบหุ่นเก่า): ขนาดช่องสวมวัดจาก BASE.step ของหุ่นเก่า [จริง จากโมเดล]
#   หัวลูกปืน 12.5 x 12.5 ยาว 10 [Joo 2026-11-19] → ช่อง 12.9 x 12.9 ลึก 10.5 + ร่องปลายแกน 5.2 ลึก 1; ตัวนอก 17.7 x 17.7, ผนัง 2.4 (หุ่นเก่า ช่อง 12.2 ลึก 12)
#   ช่องปิดรอบ (มีผนังบน) → ไม่ต้องมีตัวกดด้านบน; ปากช่องที่ x 48 (ห่างแปรง 2.0)
#   พื้น A: อุดรอยบากเดิม (x 35.6–47, y 14.1–45.9) + รูเดิม (31,22) (31,38) แล้วบากใหม่ x 32.5–47, y 21–39
#   หน้าแปลนหน้า/หลัง หนา 4 บนผิวพื้น, น็อต M3x12 หัวจมจากใต้พื้น + น็อตตัวเมียด้านบน ที่ (38,16.5) (38,43.5)
import traceback
import adsk.core
import adsk.fusion

FLOOR_T, CLR, WALL, FL_T = 5.0, 0.2, 3.0, 3.0
AX_Y, AX_Z = 30.0, 10.0
HEAD_SQ, HEAD_L = 12.5, 10.0                   # หัวลูกปืนสี่เหลี่ยม 12.5 x 12.5 ยาว 10 [จริง Joo วัด 2026-11-19]
SOCK, SOCK_L = HEAD_SQ + 2 * 0.2, HEAD_L + 0.5  # ช่องสวม 12.9 ลึก 10.5 (เผื่อรอบ 0.2, ก้น 0.5)
REL, REL_L = 5.2, 1.0                          # ร่องปลายแกน [จริง จากโมเดลหุ่นเก่า]
H_WALL, H_X1, H_FL_T = 2.4, 48.0, 4.0
HEAD_BOLTS = [(38.0, 16.5), (38.0, 43.5)]
CSK_D, CSK_DEPTH = 6.3, 1.5
MOT_BOLTS = [(216.0, 17.5), (216.0, 42.5)]
BOLT_D = 3.2
BR_X0, BR_X1, BR_R = 50.0, 200.0, 20.0
AD_X0, AD_X1, AD_D = 192.0, 202.0, 5.0          # หัวแปลง
BORE_D, BORE_FLAT, BORE_L = 3.2, 2.7, 8.0
GEAR_X = 204.0
N20_L, N20_W, N20_H = 26.0, 12.0, 10.0


def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        design = adsk.fusion.Design.cast(app.activeProduct)
        root = design.rootComponent
        M = lambda x, y, z: adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)
        tb = adsk.fusion.TemporaryBRepManager.get()
        UNI = adsk.fusion.BooleanTypes.UnionBooleanType
        DIF = adsk.fusion.BooleanTypes.DifferenceBooleanType
        INT = adsk.fusion.BooleanTypes.IntersectionBooleanType

        def box(x0, y0, z0, x1, y1, z1):
            obb = adsk.core.OrientedBoundingBox3D.create(
                M((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), adsk.core.Vector3D.create(1, 0, 0), adsk.core.Vector3D.create(0, 1, 0),
                abs(x1 - x0) / 10.0, abs(y1 - y0) / 10.0, abs(z1 - z0) / 10.0)
            return tb.createBox(obb)

        def xcyl(x0, x1, d):
            return tb.createCylinderOrCone(M(x0, AX_Y, AX_Z), d / 20.0, M(x1, AX_Y, AX_Z), d / 20.0)

        def zcyl(x, y, z0, z1, d):
            return tb.createCylinderOrCone(M(x, y, z0), d / 20.0, M(x, y, z1), d / 20.0)

        def add_part(name, solids_named):
            occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
            c = occ.component
            c.name = name
            bf = c.features.baseFeatures.add()
            bf.startEdit()
            try:
                for (n, s) in solids_named:
                    nb = c.bRepBodies.add(s, bf)
                    nb.name = n
            finally:
                bf.finishEdit()
            try:
                occ.isGrounded = True
            except Exception:
                pass
            return occ

        # 0) ลบชิ้นรุ่นก่อน (ตัวรับหัว, ตัวยึด N20, แปรงจำลอง, หัวแปลงถ้ารันซ้ำ)
        removed = []
        for occ in [o for o in root.occurrences]:
            cn = occ.component.name
            if cn.startswith('Brush_Head_Holder') or cn.startswith('Brush_Motor_Holder') or cn.startswith('Brush D40x150') or cn.startswith('Brush_Adapter'):
                removed.append(cn)
                occ.deleteMe()

        # 1) ตัวรับหัว v2 (ขนาดช่องสวมตามหุ่นเก่า) + แก้พื้น A
        px0 = H_X1 - SOCK_L                       # ก้นช่อง
        py0, py1 = AX_Y - SOCK / 2, AX_Y + SOCK / 2
        pz0, pz1 = AX_Z - SOCK / 2, AX_Z + SOCK / 2
        bx0 = px0 - REL_L - 2.0                   # หลังตัวรับ
        by0, by1, bz0, bz1 = py0 - H_WALL, py1 + H_WALL, pz0 - H_WALL, pz1 + H_WALL
        fcomp = fbody = None
        for occ in root.allOccurrences:
            b = occ.component.bRepBodies.itemByName('Floor_A')
            if b:
                fcomp, fbody = occ.component, b
        if fcomp is None:
            raise RuntimeError('ไม่พบ Floor_A')
        VR = adsk.core.ValueInput.createByReal
        FO = adsk.fusion.FeatureOperations
        POS = adsk.fusion.ExtentDirections.PositiveExtentDirection

        def zplane(z):
            if z == 0:
                return fcomp.xYConstructionPlane
            pi = fcomp.constructionPlanes.createInput()
            pi.setByOffset(fcomp.xYConstructionPlane, VR(z / 10.0))
            return fcomp.constructionPlanes.add(pi)

        def fext(name, op, z, hgt, rects=(), circles=(), taper=None):
            sk = fcomp.sketches.add(zplane(z))
            sk.name = name
            for (x0, y0, x1, y1) in rects:
                sk.sketchCurves.sketchLines.addTwoPointRectangle(sk.modelToSketchSpace(M(x0, y0, z)), sk.modelToSketchSpace(M(x1, y1, z)))
            for (x, y, d) in circles:
                sk.sketchCurves.sketchCircles.addByCenterRadius(sk.modelToSketchSpace(M(x, y, z)), d / 20.0)
            col = adsk.core.ObjectCollection.create()
            for i in range(sk.profiles.count):
                col.add(sk.profiles.item(i))
            ei = fcomp.features.extrudeFeatures.createInput(col, op)
            dd = adsk.fusion.DistanceExtentDefinition.create(VR(hgt / 10.0))
            if taper is None:
                ei.setOneSideExtent(dd, POS)
            else:
                ei.setOneSideExtent(dd, POS, VR(taper))
            ei.participantBodies = [fbody]
            fcomp.features.extrudeFeatures.add(ei)

        vol0 = fbody.volume
        fext('brush head v1 notch+holes fill', FO.JoinFeatureOperation, 0.0, FLOOR_T, rects=[(27.0, 13.0, 47.0, 47.0)])
        fext('brush side rib refill', FO.JoinFeatureOperation, FLOOR_T, 10.0, rects=[(44.0, 40.0, 47.0, 47.0)])
        fext('brush head holder notch v2', FO.CutFeatureOperation, 0.0, FLOOR_T, rects=[(bx0 - 0.5, by0 - 0.5, 47.0, by1 + 0.5)])
        fext('brush head holder bolt holes v2', FO.CutFeatureOperation, 0.0, FLOOR_T, circles=[(x, y, BOLT_D) for (x, y) in HEAD_BOLTS])
        fext('brush head holder countersinks v2', FO.CutFeatureOperation, 0.0, CSK_DEPTH, circles=[(x, y, CSK_D) for (x, y) in HEAD_BOLTS], taper=-0.785398)
        vol1 = fbody.volume
        if fcomp.bRepBodies.count != 1 and fcomp.bRepBodies.itemByName('Floor_A') is None:
            raise RuntimeError('Floor_A หายหลังแก้พื้น')

        h = box(bx0, by0, bz0, H_X1, by1, bz1)
        tb.booleanOperation(h, box(px0, py0, pz0, H_X1 + 1, py1, pz1), DIF)                                   # ช่องสวม 12.2 เปิดด้านแปรง
        tb.booleanOperation(h, box(px0 - REL_L, AX_Y - REL / 2, AX_Z - REL / 2, px0 + 0.5, AX_Y + REL / 2, AX_Z + REL / 2), DIF)   # ร่องปลายแกน
        for (x, y) in HEAD_BOLTS:
            ya, yb = (y - 5.0, by0) if y < AX_Y else (by1, y + 5.0)
            tb.booleanOperation(h, box(bx0, ya, FLOOR_T, bx0 + 10.0, yb, FLOOR_T + H_FL_T), UNI)              # หน้าแปลนบนผิวพื้น
            tb.booleanOperation(h, zcyl(x, y, FLOOR_T - 1, FLOOR_T + H_FL_T + 1, BOLT_D), DIF)
        add_part('Brush_Head_Holder v2', [('Brush_Head_Holder', h)])

        # 2) ตัวยึด N20 v2
        n0, n1 = GEAR_X, GEAR_X + N20_L
        my0, my1 = AX_Y - N20_W / 2 - CLR, AX_Y + N20_W / 2 + CLR
        mz1 = FLOOR_T + N20_H + CLR
        mx0, mx1 = n0, n1 + CLR + 1.8
        m = box(mx0, my0 - WALL, FLOOR_T, mx1, my1 + WALL, mz1 + WALL)
        tb.booleanOperation(m, box(225.0 + CLR, my0 - WALL, 2.0, mx1, my1 + WALL, FLOOR_T), UNI)
        tb.booleanOperation(m, box(mx0 - 1, my0, FLOOR_T, n1 + CLR, my1, mz1), DIF)
        tb.booleanOperation(m, box(n1, AX_Y - 3, FLOOR_T, mx1 + 1, AX_Y + 3, mz1), DIF)
        for (x, y) in MOT_BOLTS:
            ya, yb = (y - 4.5, my0 - WALL) if y < AX_Y else (my1 + WALL, y + 4.5)
            tb.booleanOperation(m, box(206.2, ya, FLOOR_T, 225.0, yb, FLOOR_T + FL_T), UNI)
            tb.booleanOperation(m, zcyl(x, y, FLOOR_T - 1, FLOOR_T + FL_T + 1, BOLT_D), DIF)
        add_part('Brush_Motor_Holder_N20 v2', [('Brush_Motor_Holder_N20', m)])

        # 3) หัวแปลง (ชิ้นพิมพ์จริง)
        ad = xcyl(AD_X0, AD_X1, AD_D)
        bore = xcyl(AD_X1 - BORE_L, AD_X1 + 1, BORE_D)
        tb.booleanOperation(bore, box(AD_X1 - BORE_L - 1, AX_Y - 5, AX_Z - BORE_D / 2, AD_X1 + 2, AX_Y + 5, AX_Z - BORE_D / 2 + BORE_FLAT), INT)
        tb.booleanOperation(ad, bore, DIF)
        add_part('Brush_Adapter N20-D5', [('Brush_Adapter', ad)])

        # 4) ชิ้นจำลอง: แปรง (มีรู Ø5 ลึก 10 [สมมติ ความลึก]) + หัวลูกปืน + N20
        br = xcyl(BR_X0, BR_X1, BR_R * 2)
        tb.booleanOperation(br, xcyl(BR_X1 - 10.0, BR_X1 + 1, 5.0), DIF)
        shaft = xcyl(AD_X1 - BORE_L + 0.2, GEAR_X, 3.0)
        tb.booleanOperation(shaft, box(AD_X1 - BORE_L - 1, AX_Y - 5, AX_Z - 1.5, GEAR_X + 1, AX_Y + 5, AX_Z + 1.0), INT)   # เพลา D แบน 2.5
        add_part('Brush D40x150 + N20 (dummy) v2', [
            ('brush', br),
            ('bearing head 12.5x12.5x10', box(H_X1 - HEAD_L, AX_Y - HEAD_SQ / 2, AX_Z - HEAD_SQ / 2, H_X1, AX_Y + HEAD_SQ / 2, AX_Z + HEAD_SQ / 2)),
            ('brush square end (to head)', box(H_X1, AX_Y - 4.0, AX_Z - 4.0, BR_X0, AX_Y + 4.0, AX_Z + 4.0)),
            ('N20 shaft D3', shaft),
            ('N20 body', box(n0, AX_Y - N20_W / 2, AX_Z - N20_H / 2, n1, AX_Y + N20_W / 2, AX_Z + N20_H / 2)),
        ])
        try:
            design.activateRootComponent()
        except Exception:
            pass
        if not globals().get('BRIDGE'):
            ui.messageBox('แก้ชุดขับแปรงแล้ว\nลบรุ่นก่อน: %s\nN20 x %.0f–%.0f (ยื่นเลยขอบพื้น %.0f), ตัวยึดถึง x %.1f\nตัวรับหัว x %.1f–%.1f, y %.1f–%.1f, z %.1f–%.1f\nปริมาตรพื้น A %.2f → %.2f cm3' % (', '.join(removed), n0, n1, n1 - 225.0, mx1, bx0, H_X1, by0, by1, bz0, bz1, vol0, vol1))
    except Exception:
        if ui:
            ui.messageBox('ผิดพลาด:\n{}'.format(traceback.format_exc()))
