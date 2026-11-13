# autoDrommate — ใส่วัสดุ/มวลให้ทุกชิ้นใน "autoDrommate chassis v1" แล้วรายงานมวล + จุดศูนย์ถ่วง (CG)
# ชิ้นพิมพ์: PETG ความหนาแน่น 1.27 g/cm³ [สเปก PETG ทั่วไป] (คิดแบบทึบ 100 %; มวลจริงตาม infill ให้ดูจาก slicer)
# ชิ้นซื้อ/ชิ้นจำลอง: ตั้งความหนาแน่นให้มวลรวมเท่ามวลเป้าหมาย (ชิ้นจำลองไม่ได้กลวงเหมือนของจริง)
# มวลเป้าหมายมาจาก 04 หัวข้อ 1b / cg_v3.py; ป้าย [จริง]/[สเปก]/[สมมติ] — ชั่งของจริงแล้วแก้ตาราง TARGET
import os
import traceback
import adsk.core
import adsk.fusion

PETG = ('PETG (autoDrommate)', 1.27)       # g/cm³ [สเปก]
BRASS = ('Brass (autoDrommate)', 8.50)     # g/cm³ [สเปก] เสา M3x40
PRINTED_BODIES = ['Floor_A', 'Floor_B', 'Deck_Front', 'Deck_Rear']
# (คำขึ้นต้นชื่อ component, มวลเป้าหมายต่อ 1 ชิ้น g, ป้าย)
TARGET = [
    ('LiPo_3S_2200', 175.0, 'สเปก'),
    ('Caster_CY-15A', 25.0, 'สมมติ'),
    ('Motor_Bracket', 15.0, 'สเปก ร้าน'),
    ('Motor_25GA370', 95.0, 'สเปก'),
    ('65mm', 35.0, 'สเปก'),          # ล้อ 65 mm (ชื่อ component ขึ้นต้น "65mm..." ยาง+ขอบล้อ ไม่รวมคัปปลิ้ง)
]
# ชิ้นย่อยที่ไม่นับรวมในมวลเป้าหมาย แต่ใส่วัสดุจริงแยก
SEPARATE = [('3MM', 'Brass (autoDrommate)', 8.50, 'คัปปลิ้งทองเหลือง 8.5 [สเปก]'),
            ('M2.5', 'Steel M2.5 (autoDrommate)', 7.85, 'น็อตเหล็ก 7.85 [สเปก]')]
STANDOFF_PREFIX = 'Standoffs_M3x40'


def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        design = adsk.fusion.Design.cast(app.activeProduct)
        root = design.rootComponent
        ACC = adsk.fusion.CalculationAccuracy.HighCalculationAccuracy

        base = None
        for i in range(app.materialLibraries.count):
            lib = app.materialLibraries.item(i)
            for j in range(lib.materials.count):
                m = lib.materials.item(j)
                if 'ABS' in m.name and 'Plastic' in m.name:
                    base = m
                    break
            if base:
                break
        if base is None:
            raise RuntimeError('ไม่พบวัสดุตั้งต้น (ABS Plastic) ในคลังวัสดุ')

        def density_prop(mat):
            for k in range(mat.materialProperties.count):
                p = mat.materialProperties.item(k)
                if 'density' in (p.id + p.name).lower():
                    return p
            raise RuntimeError('วัสดุ %s ไม่มีค่า Density' % mat.name)

        def get_mat(name):
            m = design.materials.itemByName(name)
            if m is None:
                m = design.materials.addByCopy(base, name)
            return m

        def set_density(mat, bodies, g_cm3):
            # หน่วยภายใน API ไม่แน่นอน → ตั้งค่า แล้ววัดกลับจากมวล/ปริมาตรจริง แล้วปรับตามสัดส่วนจนตรง
            p = density_prop(mat)
            p.value = g_cm3 / 1000.0          # เดา kg/cm³ ก่อน
            for b in bodies:
                b.material = mat
            for _ in range(3):
                mass_g = sum(b.physicalProperties.mass for b in bodies) * 1000.0
                vol = sum(b.physicalProperties.volume for b in bodies)
                if vol <= 0 or mass_g <= 0:
                    break
                got = mass_g / vol
                if abs(got - g_cm3) / g_cm3 < 0.001:
                    break
                p.value = p.value * g_cm3 / got
            return sum(b.physicalProperties.mass for b in bodies) * 1000.0

        rows = []
        # 1) ชิ้นพิมพ์ PETG
        pb = []
        for occ in root.allOccurrences:
            for n in PRINTED_BODIES:
                b = occ.component.bRepBodies.itemByName(n)
                if b:
                    pb.append(b)
        if pb:
            set_density(get_mat(PETG[0]), pb, PETG[1])
            for b in pb:
                rows.append((b.name, b.physicalProperties.mass * 1000.0, 'PETG 1.27 ทึบ [สเปก]'))

        # 2) ชิ้นซื้อ/จำลอง: ตั้งตามมวลเป้าหมาย รวมเนื้อในชิ้นย่อยทุกชั้น ยกเว้นชิ้นใน SEPARATE
        def is_sep(name):
            return any(name.startswith(sp[0]) for sp in SEPARATE)

        def bodies_of(occ):
            # proxy ในบริบท root (ได้ CG ตำแหน่งจริงในหุ่น) รวมชิ้นย่อยทุกชั้น ยกเว้น SEPARATE
            out = []
            for o in root.allOccurrences:
                if o.fullPathName == occ.fullPathName or o.fullPathName.startswith(occ.fullPathName + '+'):
                    if o is not occ and o.fullPathName != occ.fullPathName and is_sep(o.component.name):
                        continue
                    out += [o.bRepBodies.item(i) for i in range(o.bRepBodies.count)]
            return out

        def mass_cg(bodies):
            m = sum(bb.physicalProperties.mass for bb in bodies) * 1000.0
            if m <= 0:
                return 0.0, (0.0, 0.0, 0.0)
            c = [0.0, 0.0, 0.0]
            for bb in bodies:
                mm = bb.physicalProperties.mass * 1000.0
                p0 = bb.physicalProperties.centerOfMass
                c[0] += mm * p0.x; c[1] += mm * p0.y; c[2] += mm * p0.z
            return m, (c[0] / m, c[1] / m, c[2] / m)

        def vol_centroid(bodies):
            v = sum(bb.physicalProperties.volume for bb in bodies)
            c = [0.0, 0.0, 0.0]
            for bb in bodies:
                vv = bb.physicalProperties.volume
                p0 = bb.physicalProperties.centerOfMass
                c[0] += vv * p0.x; c[1] += vv * p0.y; c[2] += vv * p0.z
            return v, (c[0] / v, c[1] / v, c[2] / v) if v > 0 else (0, 0, 0)

        adjust = []   # (มวลจริงในแบบ, CG, มวลเป้าหมาย, CG) สำหรับชิ้นที่ใส่วัสดุไม่ได้ (เช่น linked component)

        handled = set()      # ชื่อ component ที่ใส่วัสดุแล้ว (รวมชิ้นย่อย)
        matched_paths = []
        for occ in root.allOccurrences:
            cn = occ.component.name
            if any(occ.fullPathName.startswith(mp + '+') for mp in matched_paths):
                continue
            for (pre, mass, tag) in TARGET:
                if cn.startswith(pre):
                    matched_paths.append(occ.fullPathName)
                    bodies = bodies_of(occ)
                    vol = sum(b.physicalProperties.volume for b in bodies)
                    if vol <= 0:
                        rows.append((cn, 0.0, 'ไม่มีเนื้อ!'))
                        break
                    try:
                        natives = [bb.nativeObject or bb for bb in bodies]
                        mat = get_mat('mass %s %.0fg' % (pre, mass))
                        got = set_density(mat, natives, mass / vol)
                        rows.append((cn, got, '%.0f g [%s] (%d body)' % (mass, tag, len(bodies))))
                    except Exception:
                        m0, c0 = mass_cg(bodies)
                        v0, cv = vol_centroid(bodies)
                        adjust.append((m0, c0, mass, cv))
                        rows.append((cn, mass, '%.0f g [%s] ใส่วัสดุไม่ได้ (linked?) → คิดมวลเป้าหมายที่ centroid แทน %.1f g ในแบบ' % (mass, tag, m0)))
                    handled.add(cn)
                    for ch in occ.component.allOccurrences:
                        if not is_sep(ch.component.name):
                            handled.add(ch.component.name)
                    break
            if cn.startswith(STANDOFF_PREFIX):
                bodies = [occ.component.bRepBodies.item(i) for i in range(occ.component.bRepBodies.count)]
                got = set_density(get_mat(BRASS[0]), bodies, BRASS[1])
                rows.append((cn, got, 'ทองเหลือง 8.5 [สเปก]'))
                handled.add(cn)
        sep_done = set()
        for occ in root.allOccurrences:
            cn = occ.component.name
            for (pre, mname, dens, tag) in SEPARATE:
                if cn.startswith(pre):
                    bodies = [occ.component.bRepBodies.item(i) for i in range(occ.component.bRepBodies.count)]
                    if bodies and cn not in sep_done:
                        set_density(get_mat(mname), bodies, dens)
                        sep_done.add(cn)
                    rows.append((cn, sum(b.physicalProperties.mass for b in bodies) * 1000.0, tag))
                    handled.add(cn)

        # 3) ชิ้นที่ไม่ได้ใส่วัสดุ (ใช้ค่าเดิมของ Fusion) → แจ้งให้ตรวจ
        named = set(r[0] for r in rows) | handled
        other = []
        for occ in root.allOccurrences:
            c = occ.component
            for i in range(c.bRepBodies.count):
                b = c.bRepBodies.item(i)
                if c.name not in named and b.name not in named:
                    other.append((c.name + ' / ' + b.name, b.physicalProperties.mass * 1000.0, 'ยังไม่ใส่: ' + (b.material.name if b.material else '-')))

        pp = root.getPhysicalProperties(ACC)
        M0 = pp.mass * 1000.0
        cx, cy, cz = pp.centerOfMass.x * M0, pp.centerOfMass.y * M0, pp.centerOfMass.z * M0
        total = M0
        for (m0, c0, mt, ct) in adjust:
            total += mt - m0
            cx += mt * ct[0] - m0 * c0[0]; cy += mt * ct[1] - m0 * c0[1]; cz += mt * ct[2] - m0 * c0[2]
        cg = adsk.core.Point3D.create(cx / total, cy / total, cz / total)
        lines = ['ชิ้น | มวล g | ที่มา']
        lines += ['%s | %.1f | %s' % r for r in rows + other]
        lines.append('รวมทั้งแบบ | %.1f g' % total)
        lines.append('ตรวจ: รวมจากตาราง = %.1f g' % sum(r[1] for r in rows + other))
        lines.append('CG: x = %.1f mm (กลาง 125), ห่างหน้า = %.1f mm (แกนล้อ 110), z = %.1f mm เหนือใต้พื้น' % (cg.x * 10, -cg.y * 10, cg.z * 10))
        lines.append('หมายเหตุ: ยังไม่มี Pi, Brio, Pan-Tilt, แปรง, ถัง, MDD3A, buck, ESP32, สาย, พัดลม, เปลือก ในแบบ → CG นี้ยังไม่ใช่ CG ทั้งหุ่น')
        out = os.path.join(os.path.dirname(os.path.realpath(__file__)), 'mass_report.txt')
        with open(out, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines) + '\n')
        if not globals().get('BRIDGE'):
            ui.messageBox('\n'.join(lines[-3:]) + '\n\nรายละเอียด: ' + out)
    except Exception:
        if ui:
            ui.messageBox('ผิดพลาด:\n{}'.format(traceback.format_exc()))
