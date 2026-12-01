# งาน 204 (2026-12-01): หมุนบอร์ดขยาย ESP32 (HW-777 "ESP32 ESP32S 30P") 180° ให้พอร์ตหันหลัง + ขนาดจริง 64 x 50 (Joo วัด)
# บนแบบ v100 (งาน 196) ใช้ผลงาน 203 (อ่านอย่างเดียว):
# 1) อุดรู Ø3.2 เดิม 4 รู (160,26) (209,27) (166,78) (193,78) ใน Deck_Front (203: รูกลมทะลุธรรมดา ไม่มีหัวจม)
# 2) รูใหม่ Ø3.2 ทะลุ Deck_Front สำหรับ standoff ทองเหลือง M3 h8 + สกรู M3x6 หัวกลมจากใต้ชั้น (แบบเดิม)
#    แถวหลัง (ฝั่งพอร์ต/DC) ห่าง 46 ศูนย์กลาง ที่ y = PORT_Y - ROW_BACK; แถวหน้า ห่าง 27 เยื้อง +3.4 x ที่ y = แถวหลัง - ROW_C
# 3) ลบชิ้นจำลอง ESP32 เดิม 53.4x68.2 + standoff เดิม ใส่ชิ้นจำลองใหม่: PCB 64x50, DevKit+header สูง 13.5 ยื่นหน้า 2 (Joo), แจ็ค DC ยื่นหลัง 1.5
# 4) Mini360 เลื่อน -3.7 x (x 162 → 158.3; รอบ 1 ที่ 157 ชนสมอสาย) ให้พ้นโซนปลั๊ก USB-C งอฉาก x 176–193: ตัดรางเดิม + อุดช่องสายรัดเดิม แล้วทำรางใหม่
# ตรวจชนชิ้นใหม่ทั้งหมด (รวม Deck_Front) > 1 mm3 = ย้อน timeline ไม่ save
import traceback
TAG = 'esp32_turn_180_hw777'
NEED = 'caster_real_50x31_m3_p37_5'
DECK_Z, DECK_TOP = 50.0, 54.0
RAIL_T, RAIL_H, CLR = 2.0, 3.0, 0.2
BX0, BX1 = 159.5, 209.5        # บอร์ดกว้าง 50 [จริง Joo]
PORT_Y, BL = 82.0, 64.0        # ขอบพอร์ตหันหลังที่ y 82, ยาว 64 [จริง Joo]
ROW_BACK = 13.7                # แถวรูฝั่ง DC ห่างขอบพอร์ต [ประเมินจากรูป ตรงกับเวอร์เนีย ~15 ถึงแถว header]
ROW_C = 48.0                   # ระยะระหว่างแถวรู ศูนย์ถึงศูนย์ = ขอบใน 45 + รู 3 [จริง Joo วัดฝั่งแจ็ค DC 2026-12-01]
BACK_DX, FRONT_DX, FRONT_OFF = 46.0, 27.0, 3.4   # ศูนย์รู: 43+3, 24+3 [จริง Joo วัดขอบใน + รู Ø3], เยื้อง [รูป]
BOARD_HOLE = 3.0               # [จริง Joo]
HOLE = 3.2
SO_H, SO_D = 8.0, 5.0
DEV_H, ANT = 13.5, 2.0         # DevKit บน female header สูงจาก PCB [สมมติ], โมดูลยื่นพ้นขอบหน้า [จริง Joo ~2]
OLD_HOLES = [(160.0, 26.0), (209.0, 27.0), (166.0, 78.0), (193.0, 78.0)]
MINI_OLD = (162.0, 84.0, 17.0, 11.0)
MINI_NEW = (158.3, 84.0, 17.0, 11.0)   # รอบ 2: พ้นสมอสาย Deck_Front x 152–158 y 91–99 และโซนปลั๊ก x ≥ 176
cx = (BX0 + BX1) / 2
yb = PORT_Y - ROW_BACK
yf = yb - ROW_C
NEW_HOLES = [(cx - BACK_DX / 2, yb), (cx + BACK_DX / 2, yb), (cx + FRONT_OFF - FRONT_DX / 2, yf), (cx + FRONT_OFF + FRONT_DX / 2, yf)]
BY0 = PORT_Y - BL
design = adsk.fusion.Design.cast(app.activeProduct)
if design is None:
    raise RuntimeError('ไม่ใช่แบบหุ่น')
root = design.rootComponent
tl = design.timeline
tbm = adsk.fusion.TemporaryBRepManager.get()
FO = adsk.fusion.FeatureOperations
UNI = adsk.fusion.BooleanTypes.UnionBooleanType
DIF = adsk.fusion.BooleanTypes.DifferenceBooleanType
INT = adsk.fusion.BooleanTypes.IntersectionBooleanType
M = lambda x, y, z: adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)
V = adsk.core.Vector3D.create
def box(x0, y0, z0, x1, y1, z1):
    return tbm.createBox(adsk.core.OrientedBoundingBox3D.create(M((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), V(1, 0, 0), V(0, 1, 0),
                                                                abs(x1 - x0) / 10.0, abs(y1 - y0) / 10.0, abs(z1 - z0) / 10.0))
def cyl(x, y, z0, z1, d): return tbm.createCylinderOrCone(M(x, y, z0), d / 20.0, M(x, y, z1), d / 20.0)
def union(lst):
    s = lst[0]
    for t in lst[1:]:
        tbm.booleanOperation(s, t, UNI)
    return s
def rng(bb):
    return 'x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (bb.minPoint.x * 10, bb.maxPoint.x * 10, -bb.maxPoint.y * 10, -bb.minPoint.y * 10, bb.minPoint.z * 10, bb.maxPoint.z * 10)
def find_body(name):
    for o in root.allOccurrences:
        b = o.component.bRepBodies.itemByName(name)
        if b:
            return o, o.component, b
    raise RuntimeError('ไม่พบ ' + name)
def combine(c, bname, solid, op, label):
    # ใช้ bf.bodies (itemByName หลังเพิ่มอาจได้ null — บทเรียนงาน 196)
    b = c.bRepBodies.itemByName(bname)
    bf = c.features.baseFeatures.add()
    bf.startEdit()
    try:
        c.bRepBodies.add(solid, bf).name = label
    finally:
        bf.finishEdit()
    col = adsk.core.ObjectCollection.create()
    for i in range(bf.bodies.count):
        col.add(bf.bodies.item(i))
    ci = c.features.combineFeatures.createInput(b, col)
    ci.operation = op
    c.features.combineFeatures.add(ci)
def rails_and_slots(x0, y0, L, W):
    il, iw = L + 2 * CLR, W + 2 * CLR
    xa, xb, ya, yb_ = x0, x0 + il, y0, y0 + iw
    xm = (xa + xb) / 2
    rails = [box(xa, ya - RAIL_T, DECK_TOP - 0.3, xb, ya, DECK_TOP + RAIL_H), box(xa, yb_, DECK_TOP - 0.3, xb, yb_ + RAIL_T, DECK_TOP + RAIL_H)]
    slots = [box(xm - 2.5, ya - RAIL_T - 0.25, DECK_Z - 1, xm + 2.5, ya + 0.25, DECK_TOP + RAIL_H + 1),
             box(xm - 2.5, yb_ - 0.25, DECK_Z - 1, xm + 2.5, yb_ + RAIL_T + 0.25, DECK_TOP + RAIL_H + 1)]
    return rails, slots, (xa + CLR, ya + CLR, xb - CLR, yb_ - CLR)
def comp_by_prefix(pre):
    oc = [o for o in root.occurrences if o.component.name.startswith(pre)]
    if len(oc) != 1:
        raise RuntimeError('ต้องเจอ component "%s" 1 ชิ้น แต่เจอ %d' % (pre, len(oc)))
    if not oc[0].transform2.isEqualTo(adsk.core.Matrix3D.create()):
        raise RuntimeError('transform ไม่ใช่ identity: ' + oc[0].fullPathName)
    return oc[0], oc[0].component


ok = False
if design.attributes.itemByName('autoDrommate', TAG):
    print('ทำไปแล้ว (ข้าม)')
elif not design.attributes.itemByName('autoDrommate', NEED):
    print('ไม่พบงาน 196 ในแบบนี้ (ไม่ใช่ v100?) ไม่แก้')
else:
    start = tl.markerPosition
    try:
        print('version', app.activeDocument.dataFile.versionNumber, 'timeline', start, '/', tl.count)
        print('รูใหม่:', ['(%.1f, %.1f)' % p for p in NEW_HOLES], 'บอร์ด x %.1f..%.1f y %.1f..%.1f' % (BX0, BX1, BY0, PORT_Y))
        fo, fc, fb = find_body('Deck_Front')
        if not fo.transform2.isEqualTo(adsk.core.Matrix3D.create()):
            raise RuntimeError('Deck_Front transform ไม่ใช่ identity')
        eo, ec = comp_by_prefix(('Upper deck boards v4', 'ESP32 expansion board HW-777'))   # รอบ 1 ล้มแต่ชื่อ component ค้าง
        mo, mc = comp_by_prefix('Upper deck boards v5b')
        old_esp = [ec.bRepBodies.item(i) for i in range(ec.bRepBodies.count)]
        names = sorted(b.name for b in old_esp)
        if len(old_esp) != 5 or not all(n.startswith('ESP32 ') for n in names):
            raise RuntimeError('component ESP32 เดิมไม่ใช่ 5 ชิ้นตามคาด: %s' % names)
        old_mini = [mc.bRepBodies.item(i) for i in range(mc.bRepBodies.count) if mc.bRepBodies.item(i).name.startswith('Mini360')]
        if len(old_mini) != 1:
            raise RuntimeError('ต้องเจอ Mini360 dummy 1 ชิ้น เจอ %d' % len(old_mini))
        # ---- ตรวจก่อนแก้ ----
        def void(t):
            v = tbm.copy(t); tbm.booleanOperation(v, tbm.copy(fb), DIF); return v.volume * 1000
        def solid(t):
            v = tbm.copy(t); tbm.booleanOperation(v, tbm.copy(fb), INT); return v.volume * 1000
        for (x, y) in OLD_HOLES:
            vv = void(cyl(x, y, DECK_Z, DECK_TOP, 3.6))
            if not (25.0 < vv < 40.0):   # Ø3.2 x 4 = 32.2
                raise RuntimeError('รูเดิม (%.0f,%.0f) ไม่ใช่รู Ø3.2 ตามคาด: ว่าง %.1f mm3' % (x, y, vv))
        for (x, y) in NEW_HOLES:
            s = solid(cyl(x, y, DECK_Z, DECK_TOP, 7.0))
            if s < 150.0:
                raise RuntimeError('พื้นไม่เต็มตรงรูใหม่ (%.1f,%.1f): %.1f' % (x, y, s))
        _, s_old, _ = rails_and_slots(*MINI_OLD)
        slot_fill = [box(*(lambda k: (k.minPoint.x * 10, -k.maxPoint.y * 10, DECK_Z, k.maxPoint.x * 10, -k.minPoint.y * 10, DECK_TOP))(t.boundingBox)) for t in s_old]
        for t in slot_fill:
            vv = void(t)
            if not (40.0 < vv < 55.0):   # 5 x 2.5 x 4 = 50
                raise RuntimeError('ช่องสายรัด Mini360 เดิมไม่ตามคาด: ว่าง %.1f mm3' % vv)
        rail_cut = [box(MINI_OLD[0] - 0.2, MINI_OLD[1] - RAIL_T - 0.2, DECK_TOP, MINI_OLD[0] + MINI_OLD[2] + 2 * CLR + 0.2, MINI_OLD[1], DECK_TOP + RAIL_H + 0.5),
                    box(MINI_OLD[0] - 0.2, MINI_OLD[1] + MINI_OLD[3] + 2 * CLR, DECK_TOP, MINI_OLD[0] + MINI_OLD[2] + 2 * CLR + 0.2, MINI_OLD[1] + MINI_OLD[3] + 2 * CLR + RAIL_T + 0.2, DECK_TOP + RAIL_H + 0.5)]
        r_chk, _, _ = rails_and_slots(*MINI_NEW)
        for t in r_chk:
            up = tbm.copy(t)
            tbm.booleanOperation(up, box(0, 0, DECK_TOP + 0.05, 250, 250, 80), INT)
            for rc_ in rail_cut:   # รางเดิมจะถูกตัดออก ไม่นับ
                tbm.booleanOperation(up, tbm.copy(rc_), DIF)
            vv = solid(up)
            if vv > 1.0:
                raise RuntimeError('รางใหม่ Mini360 ทับเนื้อ Deck_Front เหนือพื้น %.1f mm3 %s' % (vv, rng(up.boundingBox)))
        rs = sum(solid(t) for t in rail_cut)
        if not (120.0 < rs < 175.0):     # 203 วัดได้ 146.3
            raise RuntimeError('รางเดิม Mini360 ไม่ตามคาด: %.1f mm3' % rs)
        # ---- 1) อุดรูเดิม ----
        combine(fc, 'Deck_Front', union([cyl(x, y, DECK_Z, DECK_TOP, 3.6) for (x, y) in OLD_HOLES]), FO.JoinFeatureOperation, 'esp32 old holes fill')
        # ---- 4a) ตัดรางเดิม + อุดช่องสายรัดเดิม ----
        combine(fc, 'Deck_Front', union(rail_cut), FO.CutFeatureOperation, 'mini360 old rails cut')
        combine(fc, 'Deck_Front', union(slot_fill), FO.JoinFeatureOperation, 'mini360 old tie slots fill')
        # ---- 2) รูใหม่ ----
        combine(fc, 'Deck_Front', union([cyl(x, y, DECK_Z - 1.0, DECK_TOP + 1.0, HOLE) for (x, y) in NEW_HOLES]), FO.CutFeatureOperation, 'esp32 holes 180')
        # ---- 4b) รางใหม่ Mini360 ----
        r, s, mbox = rails_and_slots(*MINI_NEW)
        new_rails = union(r)
        rails_chk = tbm.copy(new_rails)
        combine(fc, 'Deck_Front', new_rails, FO.JoinFeatureOperation, 'mini360 rails v5d')
        combine(fc, 'Deck_Front', union(s), FO.CutFeatureOperation, 'mini360 tie slots v5d')
        # ---- 3) ชิ้นจำลอง ----
        for b in old_esp:
            ec.features.removeFeatures.add(b)
        for b in old_mini:
            mc.features.removeFeatures.add(b)
        zb = DECK_TOP + SO_H
        pcb = box(BX0, BY0, zb, BX1, PORT_Y, zb + 1.6)
        for (x, y) in NEW_HOLES:
            tbm.booleanOperation(pcb, cyl(x, y, zb - 1, zb + 3, BOARD_HOLE), DIF)
        esp_d = [('ESP32 expansion board HW-777 PCB 64x50 ports rear [measured Joo]', pcb),
                 ('ESP32 DevKit 30P + female headers envelope h13.5, module +2 past front edge [assumed, overhang Joo]', box(BX0, BY0 - ANT, zb + 1.6, BX1, PORT_Y - 2.0, zb + 1.6 + DEV_H)),
                 ('ESP32 board port-edge parts incl DC jack +1.5 [assumed, overhang Joo]', box(BX0, PORT_Y - 12.0, zb + 1.6, BX1, PORT_Y + 1.5, zb + 1.6 + 11.0))]
        for (x, y) in NEW_HOLES:
            esp_d.append(('ESP32 standoff M3 h8 brass @(%.1f,%.1f)' % (x, y), cyl(x, y, DECK_TOP, zb, SO_D)))
            esp_d.append(('M3x6 pan head under deck ESP32 @(%.1f,%.1f)' % (x, y), cyl(x, y, DECK_Z - 2.4, DECK_Z, 5.5)))
        mini_d = [('Mini360 buck (ESP32) 17x11 [assumed]', box(mbox[0], mbox[1], DECK_TOP, mbox[2], mbox[3], DECK_TOP + 4.0))]
        sap = design.appearances.itemByName('AD stand-in (not a made part)')
        for comp, dl in ((ec, esp_d), (mc, mini_d)):
            bf = comp.features.baseFeatures.add()
            bf.startEdit()
            try:
                for nm, t in dl:
                    comp.bRepBodies.add(tbm.copy(t), bf).name = nm
            finally:
                bf.finishEdit()
            for i in range(bf.bodies.count):
                if sap:
                    bf.bodies.item(i).appearance = sap
        # ---- ตรวจชน ----
        checks = esp_d + mini_d + [('Mini360 rails v5d', rails_chk)]
        own = set(n for n, _ in esp_d + mini_d)
        hard = []
        for nm, ta in checks:
            for o in root.allOccurrences:
                for j in range(o.bRepBodies.count):
                    ob = o.bRepBodies.item(j)
                    if not ob.isSolid or not ta.boundingBox.intersects(ob.boundingBox):
                        continue
                    if o.component in (ec, mc) and any(ob.name.startswith(n) for n in own):   # Fusion เติม (1) ท้ายชื่อซ้ำ
                        continue
                    if nm.startswith('Mini360 rails') and ob.name == 'Deck_Front':
                        continue
                    t2 = tbm.copy(ta)
                    tbm.booleanOperation(t2, tbm.copy(ob), INT)
                    v = t2.volume * 1000
                    if v > 1.0:
                        hard.append('%s x %s/%s: %.1f mm3 %s' % (nm[:50], o.component.name[:30], ob.name[:50], v, rng(t2.boundingBox)))
        print('ชน: %s' % (hard if hard else 'ไม่มี'))
        if hard:
            raise RuntimeError('ชน: ย้อนกลับ ไม่ save')
        ec.name = 'ESP32 expansion board HW-777 (dummy, ports rear)'   # หลังตรวจชน (เปลี่ยนชื่อไม่ถูกย้อน)
        for comp in (ec, mc):
            for i in range(comp.bRepBodies.count):
                k = comp.bRepBodies.item(i)
                if k.name.startswith(('ESP32', 'M3x6', 'Mini360')):
                    print('  %-75s %s' % (k.name[:75], rng(k.boundingBox)))
        print('Deck_Front %.1f mm3' % (fc.bRepBodies.itemByName('Deck_Front').volume * 1000))
        design.attributes.add('autoDrommate', TAG, '1')
        app.activeDocument.save('autoDrommate: ESP32 expansion board HW-777 real 64x50 turned 180 (ports rear), new holes, Mini360 -5x (204)')
        print('saved')
        ok = True
    except Exception:
        print(traceback.format_exc())
        try:
            if tl.markerPosition > start:
                tl.markerPosition = start
                tl.deleteAllAfterMarker()
                print('[ย้อน timeline กลับ %d แล้ว ไม่ save]' % start)
        except Exception:
            print('[ย้อนไม่สำเร็จ] ' + traceback.format_exc().splitlines()[-1])
if ok:
    HIDE = ('Cover_Front', 'Cover_Rear', 'Old PanTilt', 'Cover parts', 'Face_Plate', 'Eye_', 'Front_Grille', 'Fan_Cover', 'Stripe_', 'Fender_',
            'Front_Bumper', 'PanTilt_Shroud', 'Top_Handle', 'Camera_Window_Cap', 'Cover_Post')
    hidden = []
    for o in root.occurrences:
        if any(o.component.name.startswith(k) for k in HIDE) and o.isLightBulbOn:
            o.isLightBulbOn = False
            hidden.append(o)
    vp = app.activeViewport
    try:
        for tag, tgt, eye, up in (('top', (125, 125, 60), (125, 125, 420), (0, 1, 0)),
                                  ('iso_esp32', (185, 55, 62), (330, -60, 200), (0, 0, 1)),
                                  ('iso_rear_ports', (185, 80, 62), (260, 260, 190), (0, 0, 1))):
            cam = vp.camera
            cam.target = M(*tgt)
            cam.eye = M(*eye)
            cam.upVector = V(*up)
            cam.isFitView = False
            vp.camera = cam
            vp.refresh()
            adsk.doEvents()
            vp.saveAsImageFile(RESULT_PREFIX + '_%s.png' % tag, 1600, 1000)
    finally:
        for o in hidden:
            o.isLightBulbOn = True
else:
    print("ไม่ถ่ายภาพ (ไม่ได้แก้แบบ)")
