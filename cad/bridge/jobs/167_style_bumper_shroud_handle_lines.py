# งาน 167 (2026-11-26): เพิ่มรายละเอียดหน้าตา (Joo: กันชนหน้า, ฝาครอบ Pan-Tilt "ลองทำมาก่อน ถ้าไม่ดีเดี๋ยวลบ", มือจับ, เส้นแบ่งแผง "โอเคหมด")
# ข้อมูลจากงาน 166 (อ่านแบบ)
# 1) Front_Bumper (ชิ้นพิมพ์ใหม่): แท่ง x 52–198 z 18–30 y −4..0 หน้ากระจัง (กระจังหน้า y 0–2.4 z 15–50), ลบมุมหน้าบน/ล่าง 45° 1.5
#    อยู่นอกช่องมอง ToF (x ≤ 43.5 / ≥ 206.5) และเหนือช่องเศษเข้า (z < 15) → ไม่บังเซนเซอร์/การกวาด; หุ่นยาว 250 → 254
#    ยึด M3x10 หัวจม 2 ตัวที่ (85, z24) (165, z24) ทะลุกันชน + กระจัง + น็อตหลังกระจัง (หลังกระจังว่างถึงฝาครอบแปรง y ≥ 8.6)
# 2) PanTilt_Shroud (ชิ้นพิมพ์ใหม่): กล่องครอบโครงเซอร์โว pan (โครง x 93–158 y 53.5–104.5 z 145–183, ตัวเซอร์โว z 155–195)
#    นอก x 90–161 y 50–108 z 145–193 ผนัง 2, บน 2 มีช่องให้ตัวเซอร์โวโผล่ x 97–153 y 67.5–90.5; ใต้แขนหมุน (z ≥ 195) → ไม่ชนส่วนหมุน
#    ช่องสายด้าน −x y 73–85 z 145–168 (สายเซอร์โวออกที่ x 92.4 z 160); ครอบลงจากด้านบนตอนถอดแขน/หัว
#    ยึด: หูข้าง 2 หู ที่ (125, 45) (125, 113) M3 แนวดิ่งทะลุหู + แผ่นบนฐาน Pan-Tilt เดิม (ต้องเจาะ Ø3.2) + น็อตใต้แผ่น (เปิดแผ่นข้างฐาน A/B)
# 3) Top_Handle (ชิ้นพิมพ์ใหม่): มือจับบนหลังคาฝาหลัง เสา 12x14 ที่ x 80–92 / 158–170, คาน z 140–148, y 185–199, ช่องมือ 66 x 25
#    ยึด M3x10 จากใต้หลังคา (ในฝา) ขึ้นน็อตในช่องหกเหลี่ยมใต้เสา ที่ (86,192) (164,192); ไม่ใช้ยกหุ่นหนัก ๆ (ฝายึดชั้นบนด้วย M3 5 ตัว)
# 4) เส้นแบ่งแผงข้างฝา: ร่องกว้าง 1 ลึก 0.8 — เส้นคาด z 88 y 25–195 และเส้นตั้ง y 25 / 195 z 56–88 ทั้งซ้ายขวา (ผนังตรง x 26 / 224)
# ตรวจชนทุกชิ้นใหม่ > 1 mm3 = ย้อนกลับ ไม่ save
import math, traceback
TAG = 'style_bumper_shroud_handle_lines_v1'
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
def cyl(p0, p1, d0, d1=None):
    return tbm.createCylinderOrCone(M(*p0), d0 / 20.0, M(*p1), (d1 if d1 is not None else d0) / 20.0)
def hexz(x, y, z0, z1, af):
    s = af / math.sqrt(3.0)
    h = None
    for a in (0.0, 60.0, 120.0):
        r = math.radians(a)
        b = tbm.createBox(adsk.core.OrientedBoundingBox3D.create(M(x, y, (z0 + z1) / 2), V(math.cos(r), -math.sin(r), 0), V(math.sin(r), math.cos(r), 0), s / 10.0, af / 10.0, (z1 - z0) / 10.0))
        if h is None:
            h = b
        else:
            tbm.booleanOperation(h, b, UNI)
    return h
def U(a, *bs):
    for b in bs:
        tbm.booleanOperation(a, b, UNI)
    return a
def D(a, *bs):
    for b in bs:
        tbm.booleanOperation(a, b, DIF)
    return a
def mm_bb(bb):
    return 'x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (bb.minPoint.x * 10, bb.maxPoint.x * 10, -bb.maxPoint.y * 10, -bb.minPoint.y * 10, bb.minPoint.z * 10, bb.maxPoint.z * 10)
def findb(name):
    for o in root.allOccurrences:
        b = o.component.bRepBodies.itemByName(name)
        if b:
            return o, o.component, b
    raise RuntimeError('ไม่พบ ' + name)
def zsegs(b, x, y, z0, z1):
    rod = cyl((x, y, z0), (x, y, z1), 0.2)
    tbm.booleanOperation(rod, tbm.copy(b), INT)
    return [(rod.lumps.item(i).boundingBox.minPoint.z * 10, rod.lumps.item(i).boundingBox.maxPoint.z * 10) for i in range(rod.lumps.count)]
def new_part(cname, bname, tmp, ap=None):
    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    occ.component.name = cname
    bf = occ.component.features.baseFeatures.add()
    bf.startEdit()
    try:
        occ.component.bRepBodies.add(tmp, bf).name = bname
    finally:
        bf.finishEdit()
    b = bf.bodies.item(0)
    if ap is not None:
        try:
            b.appearance = ap
        except Exception:
            pass
    try:
        occ.isGrounded = True
    except Exception:
        pass
    return b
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
        dums, newparts = [], []
        _, _, grille = findb('Front_Grille')
        _, _, base = findb('Old PanTilt SERVO BASE')
        cfo, cfc, cf = findb('Cover_Front')
        cro, crc, cr = findb('Cover_Rear')
        ap_dark = grille.appearance
        ap_cover = cr.appearance
        # ---------- 1) กันชนหน้า ----------
        bp = box(52.0, -4.0, 18.0, 198.0, 0.0, 30.0)
        r2 = 1 / math.sqrt(2)
        for (z, s) in ((30.0, 1), (18.0, -1)):
            cut = tbm.createBox(adsk.core.OrientedBoundingBox3D.create(M(125.0, -4.0, z), V(1, 0, 0), V(0, -r2, s * r2), 160 / 10.0, 3.0 / 10.0 * 1.4142, 3.0 / 10.0 * 1.4142))
            D(bp, cut)
        for x in (52.0, 198.0):
            cut = tbm.createBox(adsk.core.OrientedBoundingBox3D.create(M(x, -4.0, 24.0), V(r2, -r2, 0) if x < 100 else V(-r2, -r2, 0), V(0, 0, 1), 3.0 / 10.0 * 1.4142, 3.0 / 10.0 * 1.4142, 20 / 10.0))
            D(bp, cut)
        tg = tbm.copy(grille)
        go, gc, gb = findb('Front_Grille')
        for x in (85.0, 165.0):
            hole = tbm.createCylinderOrCone(M(x, -5.0, 24.0), 0.16, M(x, 3.4, 24.0), 0.16)
            D(bp, tbm.copy(hole))
            D(bp, tbm.createCylinderOrCone(M(x, -4.01, 24.0), 0.32, M(x, -2.4, 24.0), 0.15))
            D(tg, tbm.copy(hole))
            dums.append(('M3x10 countersunk bolt [ISO 10642] bumper x%.0f' % x, tbm.createCylinderOrCone(M(x, -2.4, 24.0), 0.15, M(x, 6.0, 24.0), 0.15)))
            dums.append(('M3 hex nut [ISO 4032, round approx] behind grille x%.0f' % x, tbm.createCylinderOrCone(M(x, 2.45, 24.0), 0.275, M(x, 4.85, 24.0), 0.275)))
        newparts.append(('Front_Bumper v1', 'Front_Bumper', bp, ap_dark))
        # ---------- 2) ฝาครอบ Pan-Tilt ----------
        segs = zsegs(base, 125.0, 45.0, 100.0, 160.0) + zsegs(base, 125.0, 113.0, 100.0, 160.0)
        print('ฐาน Pan-Tilt ที่จุดยึด (125,45)/(125,113): %s' % segs)
        top_bot = min(s[0] for s in segs if s[1] > 144.0)
        print('แผ่นบนฐานหนา z %.1f..145' % top_bot)
        sh = box(90.0, 50.0, 145.0, 161.0, 108.0, 193.0)
        D(sh, box(92.0, 52.0, 144.0, 159.0, 106.0, 191.0))
        D(sh, box(97.0, 67.5, 190.0, 153.0, 90.5, 194.0))
        D(sh, box(89.0, 73.0, 144.0, 93.0, 85.0, 168.0))
        for y in (45.0, 113.0):
            ear = box(118.0, min(y, 50.0 if y < 79 else 108.0) - (0 if y < 79 else 0), 145.0, 132.0, max(y, 50.0) if y < 79 else 113.0 + 6.0, 148.0)
            ear = box(118.0, 39.0, 145.0, 132.0, 52.0, 148.0) if y < 79 else box(118.0, 106.0, 145.0, 132.0, 119.0, 148.0)
            U(sh, ear)
            D(sh, cyl((125.0, y, 144.0), (125.0, y, 149.0), 3.2))
            blen = 3.0 + (145.0 - top_bot) + 2.4
            dums.append(('M3 bolt shank D3 shroud @(125,%.0f) [need M3x%d]' % (y, int(math.ceil((blen + 1.5) / 2.0) * 2)), cyl((125.0, y, 148.0), (125.0, y, top_bot - 2.6), 3.0)))
            dums.append(('M3 hex nut [ISO 4032, round approx] under pan-tilt base top @(125,%.0f)' % y, cyl((125.0, y, top_bot - 0.05), (125.0, y, top_bot - 2.45), 5.5)))
        newparts.append(('PanTilt_Shroud v1', 'PanTilt_Shroud', sh, ap_cover))
        # เจาะรู Ø3.2 ในแผ่นบนฐาน Pan-Tilt เดิม 2 รู (ของจริงต้องเจาะเพิ่ม) — รอบแรกชนเพราะยังไม่มีรู
        bo, bc, _b = findb('Old PanTilt SERVO BASE')
        tbase = tbm.copy(base)
        for y in (45.0, 113.0):
            D(tbase, cyl((125.0, y, top_bot - 1.0), (125.0, y, 146.0), 3.2))
        base_edit = (bc, base, tbase)
        # ---------- 3) มือจับ ----------
        hd = box(80.0, 185.0, 115.0, 170.0, 199.0, 148.0)
        D(hd, box(92.0, 184.0, 114.0, 158.0, 200.0, 140.0))
        for (a, b_, c_) in ((80.0, 140.0, 1), (170.0, 140.0, -1)):
            pass
        trc = tbm.copy(cr)
        for x in (86.0, 164.0):
            D(hd, hexz(x, 192.0, 114.0, 115.0 + 2.6, 5.8), cyl((x, 192.0, 114.0), (x, 192.0, 125.0), 3.2))
            D(trc, cyl((x, 192.0, 111.0), (x, 192.0, 116.0), 3.2))
            dums.append(('M3x10 bolt from under roof [ISO 4762] handle x%.0f' % x, cyl((x, 192.0, 112.6 - 3.0), (x, 192.0, 122.6), 3.0)))
            dums.append(('M3 hex nut [ISO 4032, round approx] in handle foot x%.0f' % x, cyl((x, 192.0, 115.1), (x, 192.0, 117.5), 5.5)))
        newparts.append(('Top_Handle v1', 'Top_Handle', hd, ap_dark))
        # ---------- 4) เส้นแบ่งแผง ----------
        tcf = tbm.copy(cf)
        G_W, G_D = 1.0, 0.8
        for (xo, s) in ((26.0, 1), (224.0, -1)):
            xa, xb = xo - s * 1.0, xo + s * G_D
            x0, x1 = min(xa, xb), max(xa, xb)
            belt = box(x0, 25.0, 88.0 - G_W / 2, x1, 195.0, 88.0 + G_W / 2)
            v1 = box(x0, 25.0 - G_W / 2, 56.0, x1, 25.0 + G_W / 2, 88.0)
            v2 = box(x0, 195.0 - G_W / 2, 56.0, x1, 195.0 + G_W / 2, 88.0)
            for t_ in (tcf, trc):
                D(t_, tbm.copy(belt), tbm.copy(v1), tbm.copy(v2))
        # ---------- แทน body / ชิ้นใหม่ ----------
        for (c, old, t) in ((gc, gb, tg), (cfc, cf, tcf), (crc, cr, trc), base_edit):
            if t.lumps.count != 1:
                raise RuntimeError('%s ได้ %d ก้อน' % (old.name, t.lumps.count))
            v0 = old.volume * 1000
            nb = replace(c, old, t)
            print('%s: %.0f → %.0f mm3' % (nb.name, v0, nb.volume * 1000))
        made = []
        for (cn, bn, t, ap) in newparts:
            if t.lumps.count != 1:
                raise RuntimeError('%s ได้ %d ก้อน' % (bn, t.lumps.count))
            b = new_part(cn, bn, t, ap)
            made.append(b)
            print('%s  %s  %.1f cm3' % (bn, mm_bb(b.boundingBox), b.volume))
        docc = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        docc.component.name = 'Style parts fasteners (dummy)'
        bf = docc.component.features.baseFeatures.add()
        bf.startEdit()
        try:
            for nm, tt in dums:
                docc.component.bRepBodies.add(tt, bf).name = nm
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
        checks = [(b.name, tbm.copy(b)) for b in made] + dums
        dn = set(n for n, _ in checks)
        hard = []
        for nm, ta in checks:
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
        print('ชน: %s' % (hard if hard else 'ไม่มี'))
        if hard:
            raise RuntimeError('ชน: ย้อนกลับ ไม่ save')
        design.attributes.add('autoDrommate', TAG, '1')
        app.activeDocument.save('autoDrommate: front bumper, pan-tilt shroud, top handle, side panel lines (167)')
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
    for nm, tgt, eye in (('front_iso', (125, 100, 120), (-120, -260, 260)), ('rear_iso', (125, 150, 120), (380, 480, 280))):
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
