# autoDrommate — ฝาบน v2 (แบบ A, Joo เลือก 2026-11-20) แทน Cover_Front/Cover_Rear v1
# ทำไม: v1 เป็นกล่องเหลี่ยม Joo อยากให้ดูทันสมัย (11_SHELL_V2_STYLING.md) + Joo จะใช้ Pan-Tilt หุ่นเก่าทั้งชุดวางบนฝา + ห้ามมีช่องที่มองเห็นข้างใน
# 1) ทรง: ลบมุม 45° ขอบบนด้านข้าง 15, ขอบบนท้าย 12, ขอบบนหน้า 4, ตัดมุมแนวตั้ง 4 มุม 10 (ผนังใน = ระนาบเดียวกันเลื่อนเข้า T)
#    - หน้าแค่ 4: Brio นำทางสูงถึง z 104 ชิดผนังหน้า (ผิวใน y 10) → ผิวในระนาบลบมุมที่ y 10 = z 105.0 เหลือ 1 มม.
#    - ท้ายแค่ 12: พัดลม 40 (y 232.6–242.6, z 55–95) → ผิวในที่ y 242.6 = z 97.0 เหลือ 2 มม.
#    - ข้าง 15: ผิวในต่ำสุด = z 91.6 + (x − 26) → ที่ขอบ Pi (x 30) = z 95.6, buck สูงสุด z 63 [Fusion]
# 2) เสาแม่เหล็กมุมย้ายเข้า (ต้องห่างระนาบตัดมุม ≥ รัศมีเสา 6 → (x−26)+(y−7.6) ≥ 18.5): (31,17)→(31.5,21), (219,17)→(218.5,21),
#    (219,240)→(218.5,231), (31,240)→(31.5,231); อุดหลุมแม่เหล็กเดิมในชั้นบนแล้วเจาะใหม่
# 3) Pan-Tilt หุ่นเก่า (SERVO BASE 114 x 80 + แผ่นปิด 2 ข้าง, รูยึด M3 4 รู ระยะ 99 x 44 [จริง BASE_named.step]) วางบนหลังคาฝาหน้า
#    ศูนย์ (125, 77) → ฐาน y 35–119 (ไม่ข้ามรอยต่อ y 120); รูยึด Ø3.2 + บ่ารองใต้หลังคา Ø10 หนา 3 (หลังคา 2.4 บางเกิน) → M3x14 + น็อต
#    ช่อง Pan-Tilt เดิม 64 x 44 ถูกปิด เหลือรูร้อยสาย 30 x 20 ใต้ฐาน (ฐานเปิดล่าง [จริง] จึงบังรูนี้มิด)
# 4) ฝาหน้ารับแรงบิดเซอร์โว (MG996R ≤ ~1 N·m [สเปก 11 kg·cm @6V]) — แม่เหล็กอย่างเดียวรับเฉือนได้ ~1.1 N·m (SF ~1.1) ไม่พอ
#    → เพิ่มเสา Ø8 2 ต้น (100,77) (150,77) จากหลังคาลงถึงชั้นบน ปลายเป็นสลัก Ø4.6 ยาว 3 ลงรู Ø5.0 ในชั้นบน
#    สลัก PETG Ø4.6 รับเฉือน ~ 16.6 mm² x 25 MPa [สมมติ τ ≈ 0.5 σ] ≈ 400 N ต่อต้น ที่แขน 25 → ≫ 1 N·m; และเสาส่งน้ำหนัก Pan-Tilt ลงชั้นบนตรง ๆ
# 5) ห้ามเห็นข้างใน (Joo 2026-11-20): บากล้อเดิมเป็นช่องทะลุ (x < 37, y 72–148, z ≤ 62) → ทำเป็น "ซุ้มล้อ" ปิด: ผนังใน x 34.6–37,
#    หลังคาซุ้ม z 62–64.4, ผนังหัวท้าย y 69.6–72 / 148–150.4 (ยางสูงถึง z 58, ผิวในยาง x 33 [Fusion]); ช่องลมหน้าซ้ายยังอยู่แต่ถูกหน้ากาก (AddStyleTrimV1) บัง
# 6) รูยึดชิ้นตกแต่ง: หน้ากาก 3 รู (45,100) (205,100) (125,56) ที่ผนังหน้า; ครอบล้อ 2 รูต่อข้าง (y 95/125, z 72) ที่ผนังข้าง; ร่องแถบสีข้างละ 1 ร่อง ลึก 1 กว้าง 4.2
# สคริปต์รันซ้ำได้: ลบ Cover_* เดิม, ข้ามงานในชั้นบนที่ทำแล้ว (เช็กชื่อสเก็ตช์)
# เรขาคณิตอยู่ใน cover_geometry(G) ใช้ได้ทั้ง Fusion และ OCP (ทดสอบ/เรนเดอร์ในคลาวด์: engineering_project/tools/test_cover_v2.py)
import math
import traceback

X0, X1, Y0, Y1, Z0, Z1, T = 26.0, 224.0, 7.6, 245.0, 49.0, 110.0, 2.4
SIDE_CH, REAR_CH, FRONT_CH, CORNER = 15.0, 12.0, 4.0, 10.0
SPLIT_Y = 120.0
DECK_Z, DECK_T = 45.0, 4.0
MAG_D, MAG_H, COL_D = 8.2, 3.1, 12.0
MAGS_F_OLD = [(31.0, 17.0), (219.0, 17.0)]
MAGS_R_OLD = [(219.0, 240.0), (31.0, 240.0)]
MAGS_F = [(31.5, 21.0), (218.5, 21.0), (70.0, 114.0), (175.0, 114.0)]
MAGS_R = [(31.0, 212.0), (219.0, 165.0), (218.5, 231.0), (31.5, 231.0)]
PEGS = [(100.0, 77.0), (150.0, 77.0)]
PEG_COL_D, PEG_D, PEG_L, PEG_HOLE_D, PEG_HOLE_DEPTH = 8.0, 4.6, 3.0, 5.0, 3.5
TABS = [60.0, 190.0]
PT_C = (125.0, 77.0)
PT_HOLES = [(PT_C[0] + dx, PT_C[1] + dy) for dx in (-49.5, 49.5) for dy in (-22.0, 22.0)]
PT_BOSS_D, PT_BOSS_H = 10.0, 3.0
CABLE = (110.0, 67.0, 140.0, 87.0)
FACE_BOLTS = [(45.0, 100.0), (205.0, 100.0), (125.0, 56.0)]   # (x, z) ผนังหน้า
FENDER_BOLTS = [(100.0, 67.0), (120.0, 67.0)]                  # (y, z) ผนังข้าง เหนือหลังคาซุ้ม (z 64.4) → ครอบล้อส่วนหนา r 37–48
STRIPE = ((152.0, 62.0), (205.0, 90.0))                         # (y, z) ต้น → ปลาย
STRIPE_W, STRIPE_DEPTH = 4.2, 1.0
WELL_X_IN, WELL_TOP = 37.0, 62.0
WELL_Y0, WELL_Y1 = 74.0, 146.0          # ยาง Ø68 อยู่ y 76–144 [Fusion]; ผนังหัวท้ายหนา T → 71.6–74 / 146–148.4 (Pi เริ่ม y 150)
ESTOP = (185.0, 210.0)                  # v2: ย้ายจาก x 200 → 185 เพราะตัวสวิตช์ใต้หลังคา (40 x 30 x 35 [สมมติ]) ชนผิวในลบมุมข้างขวา


def cover_geometry(G):
    """G: backend with box(x0,y0,z0,x1,y1,z1), cyl((x,y,z),(x,y,z),d), cone(p0,p1,d0,d1), obox(c,u,v,lu,lv,lw),
    union(a,b), diff(a,b), inter(a,b), copy(a). Robot coords (mm): x left→right, y from front, z from floor-A underside."""
    r2 = 1 / math.sqrt(2)

    def halfspace(p, n):
        """กล่องใหญ่ที่ผิวหนึ่งอยู่บนระนาบ (p, n) อยู่ฝั่ง n → ใช้ลบ"""
        ln = math.sqrt(sum(k * k for k in n))
        n = [k / ln for k in n]
        a = (0.0, 0.0, 1.0) if abs(n[2]) < 0.9 else (1.0, 0.0, 0.0)
        u = (a[1] * n[2] - a[2] * n[1], a[2] * n[0] - a[0] * n[2], a[0] * n[1] - a[1] * n[0])
        lu = math.sqrt(sum(k * k for k in u))
        u = [k / lu for k in u]
        v = (n[1] * u[2] - n[2] * u[1], n[2] * u[0] - n[0] * u[2], n[0] * u[1] - n[1] * u[0])
        L = 2000.0
        c = [p[i] + n[i] * L / 2 for i in range(3)]
        return G.obox(c, u, v, L, L, L)

    def planes(shift):
        s = -shift
        P = [((X0, 0, Z1 - SIDE_CH), (-r2, 0, r2)), ((X1, 0, Z1 - SIDE_CH), (r2, 0, r2)),
             ((0, Y1, Z1 - REAR_CH), (0, r2, r2)), ((0, Y0, Z1 - FRONT_CH), (0, -r2, r2)),
             ((X0, Y0 + CORNER, 0), (-r2, -r2, 0)), ((X1, Y0 + CORNER, 0), (r2, -r2, 0)),
             ((X1, Y1 - CORNER, 0), (r2, r2, 0)), ((X0, Y1 - CORNER, 0), (-r2, r2, 0))]
        return [(tuple(p[i] + n[i] * s for i in range(3)), n) for (p, n) in P]

    def cut_planes(body, pl, only=None):
        for k, (p, n) in enumerate(pl):
            if only is None or k in only:
                body = G.diff(body, halfspace(p, n))
        return body

    outer = cut_planes(G.box(X0, Y0, Z0, X1, Y1, Z1), planes(0))
    inner = cut_planes(G.box(X0 + T, Y0 + T, Z0 - 1, X1 - T, Y1 - T, Z1 - T), planes(T))
    ext = cut_planes(G.box(X0, Y0, DECK_Z, X1, Y0 + T, Z0 + 0.01), planes(0), only=(4, 5))   # ผนังหน้าลงบังขอบหน้าชั้นบน z 45–49
    env = G.union(G.copy(outer), G.copy(ext))
    sh = G.diff(G.copy(outer), inner)
    sh = G.union(sh, ext)

    # เสาแม่เหล็ก + แท่น Brio + บ่ารอง Pan-Tilt (ตัดให้อยู่ในเปลือกนอกทีหลัง)
    for (x, y) in MAGS_F + MAGS_R:
        sh = G.union(sh, G.cyl((x, y, Z0), (x, y, Z1 - T + 0.01), COL_D))
    for (x, y) in PEGS:
        sh = G.union(sh, G.cyl((x, y, Z0), (x, y, Z1 - T + 0.01), PEG_COL_D))
    for (x, y) in PT_HOLES:
        sh = G.union(sh, G.cyl((x, y, Z1 - T - PT_BOSS_H), (x, y, Z1 - T + 0.01), PT_BOSS_D))
    sh = G.union(sh, G.box(74.0, Y0 + T - 0.01, 74.0, 176.0, 41.5, 77.0))
    sh = G.union(sh, G.box(71.6, Y0 + T - 0.01, 74.0, 74.0, 41.5, 90.0))
    sh = G.union(sh, G.box(176.0, Y0 + T - 0.01, 74.0, 178.4, 41.5, 90.0))
    sh = G.union(sh, G.box(74.0, 39.1, 74.0, 176.0, 41.5, 85.0))
    # ซุ้มล้อปิด (แทนบากทะลุ)
    sh = G.diff(sh, G.box(X0 - 1, WELL_Y0 - T, Z0 - 1, WELL_X_IN, WELL_Y1 + T, WELL_TOP))
    sh = G.diff(sh, G.box(250.0 - WELL_X_IN, WELL_Y0 - T, Z0 - 1, X1 + 1, WELL_Y1 + T, WELL_TOP))
    for side in (0, 1):
        xa, xb = (X0, WELL_X_IN) if side == 0 else (250.0 - WELL_X_IN, X1)
        well = G.box(xa, WELL_Y0 - T, Z0, xb, WELL_Y1 + T, WELL_TOP + T)
        hollow = G.box(xa - 1, WELL_Y0, Z0 - 1, WELL_X_IN - T, WELL_Y1, WELL_TOP) if side == 0 else \
            G.box(250.0 - WELL_X_IN + T, WELL_Y0, Z0 - 1, xb + 1, WELL_Y1, WELL_TOP)
        sh = G.union(sh, G.diff(well, hollow))
    sh = G.inter(sh, env)
    # ลิ้นต่อหน้า-หลัง (ติดชิ้นหน้า)
    tabs = []
    for x in TABS:
        tab = G.box(x - 6.0, 112.0, Z1 - T - 3.0, x + 6.0, 128.0, Z1 - T)
        tab = G.diff(tab, G.cyl((x, 124.0, Z1 - T - 4), (x, 124.0, Z1 + 1), 3.2))
        tabs.append(tab)
    # ช่อง/รู
    cuts = [
        G.box(80.0, Y0 - 1, 80.0, 170.0, Y0 + T + 1, 101.0),                                   # หน้าต่าง Brio นำทาง
        G.cyl((62.0, Y1 - T - 1, 75.0), (62.0, Y1 + 1, 75.0), 37.0),                          # พัดลม
        G.cyl((ESTOP[0], ESTOP[1], Z1 - T - 1), (ESTOP[0], ESTOP[1], Z1 + 1), 22.4),                      # ปุ่มฉุกเฉิน
        G.box(CABLE[0], CABLE[1], Z1 - T - 1, CABLE[2], CABLE[3], Z1 + 1),                     # รูร้อยสาย Pan-Tilt (ใต้ฐาน)
    ]
    for x in (40.0, 46.0, 52.0, 58.0, 64.0):                                                    # ช่องลมออก (หลังหน้ากาก)
        cuts.append(G.box(x, Y0 - 1, 58.0, x + 3.0, Y0 + T + 1, 98.0))
    for dx in (-16.0, 16.0):
        for dz in (-16.0, 16.0):
            cuts.append(G.cyl((62.0 + dx, Y1 - T - 1, 75.0 + dz), (62.0 + dx, Y1 + 1, 75.0 + dz), 3.2))
    for (x, y) in MAGS_F + MAGS_R:
        cuts.append(G.cyl((x, y, Z0 - 1), (x, y, Z0 + MAG_H), MAG_D))
    for x in TABS:
        cuts.append(G.cyl((x, 124.0, Z1 - T - 1), (x, 124.0, Z1 + 1), 3.2))
        cuts.append(G.cone((x, 124.0, Z1 + 0.01), (x, 124.0, Z1 - 1.5), 6.3, 3.2))
    for (x, y) in PT_HOLES:
        cuts.append(G.cyl((x, y, Z1 - T - PT_BOSS_H - 1), (x, y, Z1 + 1), 3.2))
    for (x, z) in FACE_BOLTS:
        cuts.append(G.cyl((x, Y0 - 1, z), (x, Y0 + T + 1, z), 3.2))
    for (y, z) in FENDER_BOLTS:
        cuts.append(G.cyl((X0 - 1, y, z), (X0 + T + 1, y, z), 3.2))
        cuts.append(G.cyl((X1 - T - 1, y, z), (X1 + 1, y, z), 3.2))
    (ya, za), (yb, zb) = STRIPE
    L = math.hypot(yb - ya, zb - za)
    u = (0.0, (yb - ya) / L, (zb - za) / L)
    for xs in (X0, X1):
        cuts.append(G.obox((xs, (ya + yb) / 2, (za + zb) / 2), u, (1.0, 0.0, 0.0), L, 2 * STRIPE_DEPTH, STRIPE_W))
    for c in cuts:
        sh = G.diff(sh, c)
    front = G.inter(G.copy(sh), G.box(X0 - 1, Y0 - 1, DECK_Z - 1, X1 + 1, SPLIT_Y, Z1 + 1))
    for tab in tabs:
        front = G.union(front, tab)
    for (x, y) in PEGS:
        front = G.union(front, G.cyl((x, y, Z0 - PEG_L), (x, y, Z0 + 0.01), PEG_D))
    rear = G.inter(G.copy(sh), G.box(X0 - 1, SPLIT_Y, Z0 - 1, X1 + 1, Y1 + 1, Z1 + 1))
    return {'Cover_Front': front, 'Cover_Rear': rear}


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
                obb = adsk.core.OrientedBoundingBox3D.create(M(*c), V(*u), V(*v), lu / 10.0, lv / 10.0, lw / 10.0)
                return tb.createBox(obb)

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

        def circles(c, b, name, op, z, h, pts, d):
            sk = c.sketches.add(zplane(c, z))
            sk.name = name
            for (x, y) in pts:
                sk.sketchCurves.sketchCircles.addByCenterRadius(sk.modelToSketchSpace(M(x, y, z)), d / 20.0)
            col = adsk.core.ObjectCollection.create()
            for i in range(sk.profiles.count):
                col.add(sk.profiles.item(i))
            ei = c.features.extrudeFeatures.createInput(col, op)
            ei.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(VR(h / 10.0)), POS)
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
        for occ in [o for o in root.occurrences]:
            n = occ.component.name
            if n.startswith('Cover_Front') or n.startswith('Cover_Rear'):
                removed.append(n)
                occ.deleteMe()
        msg.append('ลบรุ่นก่อน: ' + (', '.join(removed) or '-'))
        # ชิ้นจำลองแม่เหล็กของ v1 อยู่ใน 'Cover parts (dummy)' → ย้ายตำแหน่งตามเสาใหม่
        for occ in [o for o in root.occurrences]:
            if occ.component.name.startswith('Cover parts (dummy)'):
                occ.deleteMe()
                removed.append('Cover parts (dummy)')

        parts = cover_geometry(FG)
        of = add_part('Cover_Front v2', [('Cover_Front', parts['Cover_Front'])])
        orr = add_part('Cover_Rear v2', [('Cover_Rear', parts['Cover_Rear'])])

        # หลุมแม่เหล็ก/รูสลักในชั้นบน
        fc, fb = find_body('Deck_Front')
        rc, rb = find_body('Deck_Rear')
        top = DECK_Z + DECK_T
        if fc.sketches.itemByName('cover magnet pockets v2') is None:
            circles(fc, fb, 'cover magnet pockets v1 fill', FO.JoinFeatureOperation, top - MAG_H - 0.5, MAG_H + 0.5, MAGS_F_OLD, MAG_D + 0.2)
            circles(fc, fb, 'cover magnet pockets v2', FO.CutFeatureOperation, top - MAG_H, MAG_H + 0.5, MAGS_F[:2], MAG_D)
            circles(fc, fb, 'cover peg holes v2', FO.CutFeatureOperation, top - PEG_HOLE_DEPTH, PEG_HOLE_DEPTH + 0.5, PEGS, PEG_HOLE_D)
            msg.append('Deck_Front: อุดหลุมเดิม 2 + เจาะหลุมแม่เหล็กใหม่ 2 + รูสลัก 2')
        else:
            msg.append('Deck_Front: ทำไปแล้ว (ข้าม)')
        if rc.sketches.itemByName('cover magnet pockets v2') is None:
            circles(rc, rb, 'cover magnet pockets v1 fill', FO.JoinFeatureOperation, top - MAG_H - 0.5, MAG_H + 0.5, MAGS_R_OLD, MAG_D + 0.2)
            circles(rc, rb, 'cover magnet pockets v2', FO.CutFeatureOperation, top - MAG_H, MAG_H + 0.5, MAGS_R[2:], MAG_D)
            msg.append('Deck_Rear: อุดหลุมเดิม 2 + เจาะใหม่ 2')
        else:
            msg.append('Deck_Rear: ทำไปแล้ว (ข้าม)')

        # ชิ้นจำลอง (ของซื้อ): Brio นำทาง, พัดลม, แม่เหล็ก 16
        Y0T = Y0 + T
        dummies = [('Brio nav 102x27x26.5', FG.box(74.0, Y0T, 77.0, 176.0, Y0T + 26.5, 104.0)),
                   ('Fan 40x40x10', FG.box(42.0, Y1 - T - 10.0, 55.0, 82.0, Y1 - T, 95.0)),
                   ('E-stop body 40x30x35 [assumed]', FG.box(ESTOP[0] - 20, ESTOP[1] - 15, Z1 - T - 35, ESTOP[0] + 20, ESTOP[1] + 15, Z1 - T)),
                   ('E-stop head 28x10 [assumed]', FG.cyl((ESTOP[0], ESTOP[1], Z1), (ESTOP[0], ESTOP[1], Z1 + 10), 28.0))]
        for i, (x, y) in enumerate(MAGS_F + MAGS_R):
            dummies.append(('magnet cover %d' % i, FG.cyl((x, y, Z0), (x, y, Z0 + 3.0), 8.0)))
            dummies.append(('magnet deck %d' % i, FG.cyl((x, y, Z0 - 3.0), (x, y, Z0), 8.0)))
        add_part('Cover parts (dummy) v2', dummies)
        try:
            design.activateRootComponent()
        except Exception:
            pass
        msg.append('ฝาหน้า %.2f cm3, ฝาหลัง %.2f cm3' % (of.component.bRepBodies.item(0).volume, orr.component.bRepBodies.item(0).volume))
        msg.append('ฝาหน้า bodies %d, ฝาหลัง bodies %d (ต้องเป็น 1)' % (of.component.bRepBodies.count, orr.component.bRepBodies.count))
        if not globals().get('BRIDGE'):
            ui.messageBox('ฝาบน v2 แล้ว\n' + '\n'.join(msg))
        globals()['LAST_MSG'] = '\n'.join(msg)
    except Exception:
        if globals().get('BRIDGE'):
            raise
        if ui:
            ui.messageBox('ผิดพลาด:\n{}'.format(traceback.format_exc()))
