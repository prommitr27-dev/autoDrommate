# autoDrommate — ชิ้นทดสอบพิมพ์ (coupon) ก่อนพิมพ์พื้นจริง: ตรวจรอยต่อ lap, ขนาดรู, หมุด, เบ้า bracket, รูเม็ดฝังร้อน M4
# สร้างในเอกสารใหม่ (ไม่แตะ chassis) แล้ว export STL ข้างสคริปต์
# ค่าเดียวกับ BuildFloorV1 / AddCasterMountV1: plate_t 5, lap 20 (ซีกละ 2.5), bolt 3.4, dowel 3.1, csk 6.3 ลึก 1.5,
#   เบ้า bracket 32.5 x 26.3 + 0.1/ข้าง ลึก 2, insert M4 5.6 ลึก 8 [สมมติ]
import os
import traceback
import adsk.core
import adsk.fusion

T, LAP = 5.0, 20.0
BOLT, DOWEL, CSK_D, CSK_H = 3.4, 3.1, 6.3, 1.5
PLATE_W = 40.0           # กว้าง (X)
A_LEN, B_LEN = 40.0, 40.0
TEST_HOLES = [3.0, 3.1, 3.2, 3.3, 3.4, 3.5]       # หาขนาดที่หมุด Ø3 / น็อต M3 สวมพอดี
INSERT_HOLES = [5.4, 5.6, 5.8]                     # เม็ดฝังร้อน M4 [สมมติ ช่วงทั่วไป]
BRK_W, BRK_L, BRK_CLR, POCKET = 32.5, 26.3, 0.1, 2.0


def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        design = adsk.fusion.Design.cast(app.activeProduct)
        design.designType = adsk.fusion.DesignTypes.ParametricDesignType
        root = design.rootComponent
        VR = adsk.core.ValueInput.createByReal
        NEW = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
        CUT = adsk.fusion.FeatureOperations.CutFeatureOperation
        POS = adsk.fusion.ExtentDirections.PositiveExtentDirection
        P = lambda x, y: adsk.core.Point3D.create(x / 10.0, y / 10.0, 0)

        def zplane(z):
            pi = root.constructionPlanes.createInput()
            pi.setByOffset(root.xYConstructionPlane, VR(z / 10.0))
            return root.constructionPlanes.add(pi)

        def sk_at(z, name):
            s = root.sketches.add(zplane(z) if z else root.xYConstructionPlane)
            s.name = name
            return s

        def prof_all(s):
            c = adsk.core.ObjectCollection.create()
            for i in range(s.profiles.count):
                c.add(s.profiles.item(i))
            return c

        def ext(col, h, op, bodies=None, taper=None):
            ei = root.features.extrudeFeatures.createInput(col, op)
            ext_def = adsk.fusion.DistanceExtentDefinition.create(VR(h / 10.0))
            if taper is None:
                ei.setOneSideExtent(ext_def, POS)
            else:
                ei.setOneSideExtent(ext_def, POS, VR(taper))
            if bodies:
                ei.participantBodies = bodies
            return root.features.extrudeFeatures.add(ei)

        def rect_body(x0, y0, x1, y1, z, h, name):
            s = sk_at(z, name)
            s.sketchCurves.sketchLines.addTwoPointRectangle(P(x0, y0), P(x1, y1))
            b = ext(prof_all(s), h, NEW).bodies.item(0)
            b.name = name
            return b

        def holes(body, z, pts, d, depth, name, taper=None):
            s = sk_at(z, name)
            for (x, y) in pts:
                s.sketchCurves.sketchCircles.addByCenterRadius(P(x, y), d / 20.0)
            ext(prof_all(s), depth, CUT, [body], taper)

        h = T / 2
        # ชิ้น A: ตัวเต็ม y 0..A_LEN-LAP แล้วซีกล่าง (z 0..2.5) ยื่นถึง A_LEN
        A = rect_body(0, 0, PLATE_W, A_LEN - LAP, 0, T, 'Coupon_A')
        lapA = rect_body(0, A_LEN - LAP, PLATE_W, A_LEN, 0, h, 'tmpA')
        ci = root.features.combineFeatures.createInput(A, adsk.core.ObjectCollection.create())
        ci.toolBodies.add(lapA)
        root.features.combineFeatures.add(ci)
        # ชิ้น B: ซีกบน (z 2.5..5) y A_LEN-LAP..A_LEN แล้วตัวเต็มต่อไป B_LEN (วางเยื้อง X +50 เพื่อพิมพ์แยก)
        ox = PLATE_W + 10
        B = rect_body(ox, A_LEN - LAP, ox + PLATE_W, A_LEN, h, h, 'Coupon_B')
        fullB = rect_body(ox, A_LEN, ox + PLATE_W, A_LEN + B_LEN - LAP, 0, T, 'tmpB')
        ci = root.features.combineFeatures.createInput(B, adsk.core.ObjectCollection.create())
        ci.toolBodies.add(fullB)
        root.features.combineFeatures.add(ci)
        ylap = A_LEN - LAP / 2
        bolt_x, dowel_x = [10.0, 30.0], [20.0]
        # รอยต่อ: น็อต 2 ตัว + หมุด 1 ตัว ที่ y กลาง lap (ตำแหน่งตรงกันทั้ง A และ B)
        holes(A, 0, [(x, ylap - 4) for x in bolt_x], BOLT, h, 'A bolts')
        holes(A, 0, [(x, ylap - 4) for x in bolt_x], CSK_D, CSK_H, 'A csk', taper=-0.785398)
        holes(A, 0, [(x, ylap + 4) for x in dowel_x], DOWEL, h, 'A dowel')
        holes(B, h, [(ox + x, ylap - 4) for x in bolt_x], BOLT, h, 'B bolts')
        holes(B, h, [(ox + x, ylap + 4) for x in dowel_x], DOWEL, h, 'B dowel')
        # แถวรูทดสอบบน A (ส่วนหนาเต็ม)
        holes(A, 0, [(4 + 6.4 * i, 5) for i in range(len(TEST_HOLES))][:1], TEST_HOLES[0], T, 'test 3.0')
        for i, d in enumerate(TEST_HOLES[1:], 1):
            holes(A, 0, [(4 + 6.4 * i, 5)], d, T, 'test %.1f' % d)
        # รูเม็ดฝังร้อน M4 บน B (ส่วนหนาเต็ม) ลึกเต็ม 5 เพราะคูปองบาง (ของจริงลึก 8 ในแท่น)
        for i, d in enumerate(INSERT_HOLES):
            holes(B, 0, [(ox + 8 + 12 * i, A_LEN + B_LEN - LAP - 6)], d, T, 'insert %.1f' % d)
        # ชิ้น C: เบ้า bracket จริง ลึก 2 (สวม bracket ของจริงทดสอบความคลอน)
        cw, cl = BRK_W + 2 * BRK_CLR, BRK_L + 2 * BRK_CLR
        C = rect_body(2 * ox, 0, 2 * ox + cw + 10, cl + 10, 0, T, 'Coupon_C_bracket_pocket')
        s = sk_at(T - POCKET, 'bracket pocket')
        s.sketchCurves.sketchLines.addTwoPointRectangle(P(2 * ox + 5, 5), P(2 * ox + 5 + cw, 5 + cl))
        ext(prof_all(s), POCKET, CUT, [C])

        # export STL ข้างสคริปต์
        out_dir = os.path.join(os.path.dirname(os.path.realpath(__file__)), 'stl')
        os.makedirs(out_dir, exist_ok=True)
        em = design.exportManager
        for b in [A, B, C]:
            opt = em.createSTLExportOptions(b, os.path.join(out_dir, b.name + '.stl'))
            opt.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
            em.execute(opt)
        if not globals().get('BRIDGE'):
            ui.messageBox('สร้างชิ้นทดสอบ A/B/C และ export STL ที่\n' + out_dir)
    except Exception:
        if ui:
            ui.messageBox('ผิดพลาด:\n{}'.format(traceback.format_exc()))
