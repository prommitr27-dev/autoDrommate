# autoDrommate — ชิ้นตกแต่งแบบ A + ปิดช่องที่มองเห็นข้างใน (Joo 2026-11-20) รันหลัง ReshapeCoverV2
# ชิ้นตกแต่งพิมพ์ infill 10 % (Joo) — ชิ้นบาง 2–3 มม. ส่วนใหญ่เป็นผนัง จึงเบาลงไม่มาก (ดู slicer)
# 1) Face_Plate: หน้ากากเข้ม x 40–210 z 52–103 หนา 2.6 ลอยจากผนังหน้า 3 มม. (ซี่รอบขอบ) → บังช่องลมออกหน้าซ้าย
#    ลมออกทางล่างของช่องซ้าย (x 42.4–74) เท่านั้น ช่องขวาปิด; ขอบรอบหน้าต่าง Brio มีซี่กั้นไม่ให้มองเข้าช่องลม
#    ยึด M3x12 หัวจม 3 ตัว (45,100) (205,100) (125,56) ผ่านบ่า Ø7 + ผนังฝา + น็อตด้านใน
# 2) Eye_L / Eye_R: ชิ้น PETG ใส/ขาวเสียบช่อง 26 x 6 ในหน้ากาก มีปีกด้านหลังกันหลุด (ติดกาว) — ยังไม่ใส่ LED (ถ้าใส่ต้องแก้ผังไฟ 05)
# 3) Front_Grille: ปิดช่องเหนือฝาครอบแปรง x 43.5–206.5 z 15–45 (วางบนซี่หน้าพื้น z 15) + ขอบบน y 0–7.6 ปิดด้านบน
#    ร่องตกแต่งไม่ทะลุ 3 ร่อง; ยึดด้วยหู 2 หูใต้ชั้นบน: M3x10 หัวจมจากบนชั้นบนที่ (100,14) (150,14) + น็อตในหลุมหกเหลี่ยม
#    ระยะฝาครอบแปรง: ผิวนอกฝาครอบ r 24 รอบ (y 30, z 10) → ที่ z 15 อยู่ y 6.5 > 2.4 ✓; ช่องเศษเข้าใต้ z 15 ยังโล่ง (ต้องมีเพื่อกวาด)
# 4) Fender_L / Fender_R: ซุ้มโค้งเหนือยาง (ยาง r 34 [Fusion]) x 3–26 / 224–247: ส่วนหนา r 37–48 กว้าง 8 ติดผนังฝา + ปีกนอกบาง r 37–40.4
#    ยึดด้วย heat-set M3 (รู Ø4.0 ลึก 4.5) ในส่วนหนาที่ (y 100/120, z 67) + M3x8 จากด้านในฝา (รูในฝา ReshapeCoverV2 FENDER_BOLTS) → มองไม่เห็นหัวน็อต
#    ที่ y 100 ส่วนหนาอยู่ z 61.1–72.4 → รู Ø4 ที่ z 65–69 อยู่ในเนื้อ ✓; ผนังฝามีตั้งแต่ z 64.4 ✓
# 5) Wheel_Liner_L / Wheel_Liner_R: แผงกันมองใต้ชั้นบนข้างล้อ (z 5–45) ผนังใน x 36.5–38.1 (เว้นช่องที่ bracket เหล็กปิดอยู่แล้ว y 96.5–123.5 z ≤ 39.5)
#    + ผนังหัวท้าย y 70.4–72 / 148–149.6 + ปีกบนพื้น A ยึด M3x10 หัวจมจากใต้พื้น + น็อตบนปีก ที่ (41.1, 84) (41.1, 136)
# 6) Fan_Cover v2: บานเกล็ด 45° x 38–86 z 50–97.4 y 245–249 (ลมเข้าได้ มองไม่ทะลุ); ใช้รูน็อตพัดลมคู่บน (46,91) (78,91) M3x30
# 7) Stripe_L / Stripe_R: แถบ PETG น้ำเงิน 4.0 x 1.2 เสียบร่องข้างฝา (ร่อง 4.2 ลึก 1) ติดกาว
# 8) Battery_Door: ช่องนิ้ว 20 x 8 เดิมทะลุ → เติมด้านใน 1.5 มม. เป็นหลุมลึก 2.5 (มองไม่เห็นแบต)
import math
import traceback

FACE_X0, FACE_X1, FACE_Z0, FACE_Z1 = 40.0, 210.0, 52.0, 103.0
FACE_Y0, FACE_Y1, WALL_Y = 2.0, 4.6, 7.6
FACE_CH = 7.0
FACE_BOLTS = [(45.0, 100.0), (205.0, 100.0), (125.0, 56.0)]
WIN = (78.0, 78.0, 172.0, 101.0)
EYES = [(46.0, 86.0, 72.0, 92.0), (178.0, 86.0, 204.0, 92.0)]
GR_X0, GR_X1, GR_Z0, GR_Z1 = 43.5, 206.5, 15.0, 45.0
GR_BOLTS = [(100.0, 14.0), (150.0, 14.0)]
AXLE_Y, AXLE_Z = 110.0, 25.5
FEN_R0, FEN_R1, FEN_ZMIN = 37.0, 40.4, 49.5   # ปลายซุ้มสูงกว่าชั้นบน (z 49) ไม่ต้องพึ่งบากชั้นบน
FEN_BOLTS = [(100.0, 67.0), (120.0, 67.0)]
FEN_R2, FEN_THICK_W = 48.0, 8.0   # ส่วนหนาติดตัวหุ่น r 37–48 กว้าง 8 (x 18–26) รับ heat-set; ปีกนอกบาง r 37–40.4
LINER_HOLES_Y = [84.0, 136.0]
FAN_HOLES = [(46.0, 91.0), (78.0, 91.0)]
X0, X1 = 26.0, 224.0
STRIPE = ((152.0, 62.0), (205.0, 90.0))


def trim_geometry(G):
    r2 = 1 / math.sqrt(2)

    def halfspace(p, n):
        ln = math.sqrt(sum(k * k for k in n))
        n = [k / ln for k in n]
        a = (0.0, 0.0, 1.0) if abs(n[2]) < 0.9 else (1.0, 0.0, 0.0)
        u = (a[1] * n[2] - a[2] * n[1], a[2] * n[0] - a[0] * n[2], a[0] * n[1] - a[1] * n[0])
        lu = math.sqrt(sum(k * k for k in u))
        u = [k / lu for k in u]
        v = (n[1] * u[2] - n[2] * u[1], n[2] * u[0] - n[0] * u[2], n[0] * u[1] - n[1] * u[0])
        L = 2000.0
        return G.obox([p[i] + n[i] * L / 2 for i in range(3)], u, v, L, L, L)

    def hexprism(cx, cy, z0, z1, af):
        h = None
        for a in (0.0, 60.0, 120.0):
            n = (math.cos(math.radians(a)), math.sin(math.radians(a)), 0.0)
            b = G.obox((cx, cy, (z0 + z1) / 2), n, (0.0, 0.0, 1.0), af, z1 - z0, af * 2)
            h = b if h is None else G.inter(h, b)
        return h

    out = {}
    # 1) หน้ากาก
    sil = G.box(FACE_X0, FACE_Y0, FACE_Z0, FACE_X1, WALL_Y, FACE_Z1)
    sil = G.diff(sil, halfspace((FACE_X0, 0, FACE_Z1 - FACE_CH), (-r2, 0, r2)))
    sil = G.diff(sil, halfspace((FACE_X1, 0, FACE_Z1 - FACE_CH), (r2, 0, r2)))
    plate = G.inter(G.copy(sil), G.box(FACE_X0 - 1, FACE_Y0, FACE_Z0 - 1, FACE_X1 + 1, FACE_Y1, FACE_Z1 + 1))
    yb0, yb1 = FACE_Y1 - 0.01, WALL_Y
    ribs = [G.box(FACE_X0, yb0, FACE_Z1 - 2.6, FACE_X1, yb1, FACE_Z1),                      # บน
            G.box(FACE_X0, yb0, FACE_Z0, FACE_X0 + 2.4, yb1, FACE_Z1),                      # ซ้าย
            G.box(FACE_X1 - 2.4, yb0, FACE_Z0, FACE_X1, yb1, FACE_Z1),                      # ขวา
            G.box(WIN[0] - 2.4, yb0, WIN[1] - 2.4, WIN[0], yb1, FACE_Z1),                   # กรอบหน้าต่างซ้าย
            G.box(WIN[2], yb0, WIN[1] - 2.4, WIN[2] + 2.4, yb1, FACE_Z1),                   # กรอบหน้าต่างขวา
            G.box(WIN[0] - 2.4, yb0, WIN[1] - 2.4, WIN[2] + 2.4, yb1, WIN[1]),              # กรอบหน้าต่างล่าง
            G.box(74.0, yb0, FACE_Z0, FACE_X1, yb1, FACE_Z0 + 2.4)]                         # ล่างขวา (ช่องขวาปิด)
    for (x, z) in FACE_BOLTS:
        ribs.append(G.cyl((x, yb0, z), (x, yb1, z), 7.0))
    rib = ribs[0]
    for b in ribs[1:]:
        rib = G.union(rib, b)
    rib = G.inter(rib, G.copy(sil))
    face = G.union(plate, rib)
    face = G.diff(face, G.box(WIN[0], FACE_Y0 - 1, WIN[1], WIN[2], WALL_Y + 1, WIN[3]))
    for (x0, z0, x1, z1) in EYES:
        face = G.diff(face, G.box(x0, FACE_Y0 - 1, z0, x1, FACE_Y1 + 0.5, z1))
    for (x, z) in FACE_BOLTS:
        face = G.diff(face, G.cyl((x, FACE_Y0 - 1, z), (x, WALL_Y + 1, z), 3.2))
        face = G.diff(face, G.cone((x, FACE_Y0 - 0.01, z), (x, FACE_Y0 + 1.55, z), 6.3, 3.2))
    out['Face_Plate'] = face
    # 2) ตา
    for k, (x0, z0, x1, z1) in enumerate(EYES):
        e = G.box(x0 + 0.2, FACE_Y0, z0 + 0.2, x1 - 0.2, FACE_Y1, z1 - 0.2)
        e = G.union(e, G.box(x0 - 1, FACE_Y1, z0 - 1, x1 + 1, FACE_Y1 + 1.0, z1 + 1))
        out['Eye_L' if k == 0 else 'Eye_R'] = e
    # 3) กระจังหน้า
    gr = G.box(GR_X0, 0.0, GR_Z0, GR_X1, 2.4, GR_Z1)
    gr = G.union(gr, G.box(GR_X0, 2.39, GR_Z1 - 2.0, GR_X1, WALL_Y, GR_Z1))
    for (x, y) in GR_BOLTS:
        tab = G.box(x - 6.0, WALL_Y - 0.01, GR_Z1 - 4.0, x + 6.0, 18.0, GR_Z1)
        tab = G.diff(tab, G.cyl((x, y, GR_Z1 - 5), (x, y, GR_Z1 + 1), 3.2))
        tab = G.diff(tab, G.cyl((x, y, GR_Z1 - 5), (x, y, GR_Z1 - 4.0 + 2.5), 6.4))   # หลุมน็อต M3 (5.5 AF) จากล่าง ลึก 2.5
        gr = G.union(gr, tab)
    for z in (22.0, 29.0, 36.0):
        gr = G.diff(gr, G.box(60.0, -1.0, z, 190.0, 1.0, z + 2.0))
    out['Front_Grille'] = gr
    # 4) ครอบล้อ
    for side in (0, 1):
        xa, xb = (3.0, X0) if side == 0 else (X1, 247.0)
        tx0, tx1 = (X0 - FEN_THICK_W, X0) if side == 0 else (X1, X1 + FEN_THICK_W)
        thin = G.cyl((xa, AXLE_Y, AXLE_Z), (xb, AXLE_Y, AXLE_Z), 2 * FEN_R1)
        thick = G.cyl((tx0, AXLE_Y, AXLE_Z), (tx1, AXLE_Y, AXLE_Z), 2 * FEN_R2)
        f = G.union(thin, thick)
        f = G.diff(f, G.cyl((xa - 1, AXLE_Y, AXLE_Z), (xb + 1, AXLE_Y, AXLE_Z), 2 * FEN_R0))
        f = G.inter(f, G.box(xa, 50.0, FEN_ZMIN, xb, 170.0, 90.0))
        for (y, z) in FEN_BOLTS:
            xs, xe = (X0 + 0.01, X0 - 4.5) if side == 0 else (X1 - 0.01, X1 + 4.5)
            f = G.diff(f, G.cyl((xs, y, z), (xe, y, z), 4.0))
        out['Fender_L' if side == 0 else 'Fender_R'] = f
    # 5) แผงกันมองล่าง
    for side in (0, 1):
        m = (lambda x: x) if side == 0 else (lambda x: 250.0 - x)
        def bx(x0, y0, z0, x1, y1, z1):
            return G.box(min(m(x0), m(x1)), y0, z0, max(m(x0), m(x1)), y1, z1)
        ln = bx(36.5, 70.4, 5.0, 38.1, 149.6, 45.0)
        ln = G.diff(ln, bx(36.0, 96.5, 4.0, 38.6, 123.5, 39.5))
        ln = G.union(ln, bx(25.0, 70.4, 5.0, 36.6, 72.0, 45.0))
        ln = G.union(ln, bx(25.0, 148.0, 5.0, 36.6, 149.6, 45.0))
        for (ya, yb) in ((74.0, 94.0), (126.0, 146.0)):
            ln = G.union(ln, bx(38.0, ya, 5.0, 43.8, yb, 8.0))        # v1.1: ถึง x 43.8 (ซี่ข้างช่องแปรงพื้น A x 44–47, y 40–94 สูง 10; v1 ทับ 0.1 = 6 mm³)
        for y in LINER_HOLES_Y:
            ln = G.diff(ln, G.cyl((m(41.1), y, 4.0), (m(41.1), y, 9.0), 3.2))
            ln = G.diff(ln, hexprism(m(41.1), y, 8.0 - 2.5, 9.0, 5.6))   # หลุมน็อตหกเหลี่ยม ด้านแบนหันหาซี่ → ขอบน็อต x 43.85 < ซี่ 44
        out['Wheel_Liner_L' if side == 0 else 'Wheel_Liner_R'] = ln
    # 6) ฝาครอบพัดลม v2 (Joo 2026-11-21: ฝาตันเดิมลมเข้าแค่ร่องล่าง 2 x 43 = ~90 mm² ไม่พอ)
    #    บานเกล็ดเอียง 45° (ขอบนอกต่ำกว่าขอบใน) ระยะห่าง 4 = ความลึกฝา → มองแนวนอนทะลุไม่ได้ (ข้างหลังคือใบพัดลมอยู่แล้ว)
    #    หนาเกล็ด 1.2 (3 เส้น) → ช่องลมตั้งฉาก 4·sin45 − 1.2 = 1.63 x 43.2 x 11 เกล็ด ≈ 770 mm² + ขอบล่างเปิด
    #    เทียบช่องลมพัดลม 40 mm ≈ Ø38 − ดุม Ø15 ≈ 960 mm² [สมมติ ดุม] → ~80 % ของพื้นที่พัดลม
    #    พิมพ์หน้านอก (y 249) ลงฐาน: เกล็ดยกขึ้น 45° พิมพ์ได้ไม่ต้อง support
    FX0, FX1, FZ0, FZ1, FY0, FY1, FR = 38.0, 86.0, 50.0, 97.4, 245.0, 249.0, 2.4
    fc = G.union(G.box(FX0, FY0, FZ1 - FR, FX1, FY1, FZ1), G.box(FX0, FY0, FZ0, FX0 + FR, FY1, FZ1))
    fc = G.union(fc, G.box(FX1 - FR, FY0, FZ0, FX1, FY1, FZ1))
    r2 = math.sqrt(0.5)
    clip = G.box(FX0 + FR - 0.01, FY0, FZ0, FX1 - FR + 0.01, FY1, FZ1 - FR + 0.01)
    zc = FZ0 + 2.6          # เกล็ดแรกปิดถึงขอบล่าง z 50 (เกล็ดกินช่วง zc ± 2.85)
    while zc < FZ1 - FR:     # เกล็ดสุดท้าย zc 92.6 ปิดถึงคานบน z 95
        sl = G.obox(((FX0 + FX1) / 2, (FY0 + FY1) / 2, zc), (1.0, 0.0, 0.0), (0.0, r2, -r2), FX1 - FX0 - 2 * FR + 0.02, 4.0 / r2 + 2.0, 1.2)
        fc = G.union(fc, G.inter(sl, G.copy(clip)))
        zc += 4.0
    for (x, z) in FAN_HOLES:
        fc = G.union(fc, G.cyl((x, FY0, z), (x, FY1, z), 7.0))
        fc = G.diff(fc, G.cyl((x, 244.0, z), (x, 250.0, z), 3.2))
        fc = G.diff(fc, G.cone((x, FY1 + 0.01, z), (x, FY1 - 1.56, z), 6.3, 3.2))
    out['Fan_Cover'] = fc
    # 7) แถบสี
    (ya, za), (yb, zb) = STRIPE
    L = math.hypot(yb - ya, zb - za)
    u = (0.0, (yb - ya) / L, (zb - za) / L)
    out['Stripe_L'] = G.obox((X0 - 0.2 + 0.6 - 0.0, (ya + yb) / 2, (za + zb) / 2), u, (1.0, 0.0, 0.0), L - 0.4, 1.2, 4.0)
    out['Stripe_R'] = G.obox((X1 + 0.2 - 0.6, (ya + yb) / 2, (za + zb) / 2), u, (1.0, 0.0, 0.0), L - 0.4, 1.2, 4.0)
    # 8) เติมช่องนิ้วฝาแบต (ใช้ join กับ Battery_Door)
    out['_door_fill'] = G.box(115.0, 246.0, 25.0, 135.0, 247.5, 33.0)
    return out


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
        V = lambda x, y, z: adsk.core.Vector3D.create(x, -y, z)
        VR = adsk.core.ValueInput.createByReal
        FO = adsk.fusion.FeatureOperations
        POS = adsk.fusion.ExtentDirections.PositiveExtentDirection
        tb = adsk.fusion.TemporaryBRepManager.get()
        BT = adsk.fusion.BooleanTypes
        msg = []

        class FG:
            @staticmethod
            def box(x0, y0, z0, x1, y1, z1):
                obb = adsk.core.OrientedBoundingBox3D.create(
                    M((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), adsk.core.Vector3D.create(1, 0, 0), adsk.core.Vector3D.create(0, 1, 0),
                    abs(x1 - x0) / 10.0, abs(y1 - y0) / 10.0, abs(z1 - z0) / 10.0)
                return tb.createBox(obb)

            @staticmethod
            def obox(c, u, v, lu, lv, lw):
                return tb.createBox(adsk.core.OrientedBoundingBox3D.create(M(*c), V(*u), V(*v), lu / 10.0, lv / 10.0, lw / 10.0))

            @staticmethod
            def cyl(p0, p1, d):
                return tb.createCylinderOrCone(M(*p0), d / 20.0, M(*p1), d / 20.0)

            @staticmethod
            def cone(p0, p1, d0, d1):
                return tb.createCylinderOrCone(M(*p0), d0 / 20.0, M(*p1), d1 / 20.0)

            @staticmethod
            def union(a, b):
                tb.booleanOperation(a, b, BT.UnionBooleanType)
                return a

            @staticmethod
            def diff(a, b):
                tb.booleanOperation(a, b, BT.DifferenceBooleanType)
                return a

            @staticmethod
            def inter(a, b):
                tb.booleanOperation(a, b, BT.IntersectionBooleanType)
                return a

            @staticmethod
            def copy(a):
                return tb.copy(a)

        def find_body(name):
            for occ in root.allOccurrences:
                b = occ.component.bRepBodies.itemByName(name)
                if b:
                    return occ.component, b
            raise RuntimeError('ไม่พบ ' + name)

        def zplane(c, z):
            pi = c.constructionPlanes.createInput()
            pi.setByOffset(c.xYConstructionPlane, VR(z / 10.0))
            return c.constructionPlanes.add(pi)

        def circles(c, b, name, op, z, h, pts, d, taper=None):
            sk = c.sketches.add(zplane(c, z) if z != 0 else c.xYConstructionPlane)
            sk.name = name
            for (x, y) in pts:
                sk.sketchCurves.sketchCircles.addByCenterRadius(sk.modelToSketchSpace(M(x, y, z)), d / 20.0)
            col = adsk.core.ObjectCollection.create()
            for i in range(sk.profiles.count):
                col.add(sk.profiles.item(i))
            ei = c.features.extrudeFeatures.createInput(col, op)
            dd = adsk.fusion.DistanceExtentDefinition.create(VR(h / 10.0))
            if taper is None:
                ei.setOneSideExtent(dd, POS)
            else:
                ei.setOneSideExtent(dd, POS, VR(taper))
            ei.participantBodies = [b]
            c.features.extrudeFeatures.add(ei)

        def add_part(name, solids_named):
            occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
            c = occ.component
            c.name = name
            bf = c.features.baseFeatures.add()
            bf.startEdit()
            try:
                for (n, s) in solids_named:
                    c.bRepBodies.add(s, bf).name = n
            finally:
                bf.finishEdit()
            try:
                occ.isGrounded = True
            except Exception:
                pass
            return occ

        removed = []
        names = ('Face_Plate', 'Eye_L', 'Eye_R', 'Front_Grille', 'Fender_L', 'Fender_R', 'Wheel_Liner_L', 'Wheel_Liner_R',
                 'Fan_Cover', 'Stripe_L', 'Stripe_R', 'Trim parts (dummy)')
        for occ in [o for o in root.occurrences]:
            if occ.component.name.startswith(names):
                removed.append(occ.component.name)
                occ.deleteMe()
        msg.append('ลบรุ่นก่อน: ' + (', '.join(removed) or '-'))

        P = trim_geometry(FG)
        vols = []
        for n in ('Face_Plate', 'Eye_L', 'Eye_R', 'Front_Grille', 'Fender_L', 'Fender_R', 'Wheel_Liner_L', 'Wheel_Liner_R',
                  'Fan_Cover', 'Stripe_L', 'Stripe_R'):
            o = add_part(n + ' v1', [(n, P[n])])
            c = o.component
            vols.append('%s %.2f cm3 (%d body)' % (n, c.bRepBodies.item(0).volume, c.bRepBodies.count))
        msg += vols

        # ฝาแบต: เติมช่องนิ้ว → หลุม
        dc, db = find_body('Battery_Door')
        if dc.attributes.itemByName('autoDrommate', 'door_recess_v1') is None:
            bf = dc.features.baseFeatures.add()
            bf.startEdit()
            try:
                dc.bRepBodies.add(P['_door_fill'], bf).name = 'door recess fill'
            finally:
                bf.finishEdit()
            fill = dc.bRepBodies.itemByName('door recess fill')
            tools = adsk.core.ObjectCollection.create()
            tools.add(fill)
            ci = dc.features.combineFeatures.createInput(db, tools)
            ci.operation = FO.JoinFeatureOperation
            dc.features.combineFeatures.add(ci)
            dc.attributes.add('autoDrommate', 'door_recess_v1', '1')
            msg.append('ฝาแบต: ช่องนิ้วเป็นหลุมลึก 2.5 แล้ว')
        else:
            msg.append('ฝาแบต: ทำไปแล้ว (ข้าม)')

        # รูยึดกระจังในชั้นบน (หัวจมจากบน) และรูยึดแผงกันมองในพื้น A (หัวจมจากล่าง)
        fc, fb = find_body('Deck_Front')
        if fc.sketches.itemByName('grille bolt holes') is None:
            circles(fc, fb, 'grille bolt holes', FO.CutFeatureOperation, 45.0, 4.0, GR_BOLTS, 3.2)
            circles(fc, fb, 'grille bolt countersinks', FO.CutFeatureOperation, 49.0 - 1.5, 1.5, GR_BOLTS, 3.2, 0.785398)
            msg.append('Deck_Front: รูกระจัง 2')
        ac, ab = find_body('Floor_A')
        pts = [(41.1, y) for y in LINER_HOLES_Y] + [(250.0 - 41.1, y) for y in LINER_HOLES_Y]
        if ac.sketches.itemByName('wheel liner bolt holes') is None:
            circles(ac, ab, 'wheel liner bolt holes', FO.CutFeatureOperation, 0, 5.0, pts, 3.2)
            circles(ac, ab, 'wheel liner countersinks', FO.CutFeatureOperation, 0, 1.55, pts, 6.3, -0.785398)
            msg.append('Floor_A: รูแผงกันมอง 4')

        # ชิ้นจำลอง: heat-set ในครอบล้อ, น็อต
        d = []
        for (y, z) in FEN_BOLTS:
            d.append(('heat-set fender L y%.0f' % y, FG.cyl((X0 - 0.01, y, z), (X0 - 4.0, y, z), 4.0)))
            d.append(('heat-set fender R y%.0f' % y, FG.cyl((X1 + 0.01, y, z), (X1 + 4.0, y, z), 4.0)))
        add_part('Trim parts (dummy) v1', d)
        try:
            design.activateRootComponent()
        except Exception:
            pass
        if not globals().get('BRIDGE'):
            ui.messageBox('ชิ้นตกแต่ง v1 แล้ว\n' + '\n'.join(msg))
        globals()['LAST_MSG'] = '\n'.join(msg)
    except Exception:
        if globals().get('BRIDGE'):
            raise
        if ui:
            ui.messageBox('ผิดพลาด:\n{}'.format(traceback.format_exc()))
