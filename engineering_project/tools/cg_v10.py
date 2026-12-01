"""CG v10 (2026-12-01): Fusion v105 (ชั้นบน v5e, XL4015 1 ตัว, MINI560 x2, ESP32 หมุน 180, ล้อประคองจริง, ฝา M3, ครอบล้อ, กันชน, หูหิ้ว)
ตำแหน่งทุกชิ้นจาก Fusion job 218 (cad/bridge/results/218_bodies_for_cg_v105.log, 374 body)
ชิ้นพิมพ์: ปริมาตร x ความหนาแน่น x k (สัดส่วนเนื้อจริง [สมมติ] ต้องยืนยันด้วย slicer)
ชิ้นซื้อ: มวลสเปก/สมมติ วางที่ centroid (ถ่วงปริมาตร) ของชิ้นจำลอง/โมเดลผู้ขาย ต่อ occurrence
น็อต/สกรู/เสา: ปริมาตร x เหล็ก/ทองเหลือง"""
import os, collections
AXLE, CASTER, TRACK, GROUND = 110.0, 230.0, 213.0, -10.0
PETG, PLA, BRASS, STEEL = 1.27, 1.24, 8.5, 7.85
STRUCT = ('Floor_A', 'Floor_B', 'Deck_Front', 'Deck_Rear', 'Brush_Head_Holder', 'Brush_Motor_Holder_N20', 'Brush_Adapter',
          'Debris_Tray', 'Brush_Guard', 'Cover_Post_L', 'Cover_Post_R')
SHELL = ('Skirt_FL', 'Skirt_FR', 'Skirt_RL', 'Skirt_RR', 'Battery_Door', 'Cover_Front', 'Cover_Rear', 'Camera_Window_Cap',
         'Top_Handle', 'Front_Bumper', 'PanTilt_Shroud')
TRIM = ('Face_Plate', 'Front_Grille', 'Fender_L', 'Fender_R', 'Wheel_Liner_L', 'Wheel_Liner_R', 'Fan_Cover')
SOLID = ('Eye_L', 'Eye_R', 'Stripe_L', 'Stripe_R')
# ชิ้นซื้อทั้ง occurrence: (คำนำหน้า path ของ occurrence, กรัม, ที่มา) — มวลรวมวางที่ centroid ของทุก body ใน occurrence
OCC_FIXED = [
    ('Motor_25GA370-20.4x (1):1+Motor_25GA370', 95.0, 'มอเตอร์ [สเปก]'), ('Motor_25GA370-20.4x (1):2+Motor_25GA370', 95.0, 'มอเตอร์ [สเปก]'),
    ('mg996R_v2:1', 55.0, 'MG996R [สเปก]'), ('mg996R_v2:2', 55.0, 'MG996R [สเปก]'),
    ('mg996_arm_4pad:1', 3.0, '[สมมติ]'), ('mg996_arm_4pad:2', 3.0, '[สมมติ]'),
    ('U Bracket:1', 15.0, 'ขาจับเซอร์โวเหล็ก [สมมติ]'), ('Multi Purpose Bracket:1', 15.0, '[สมมติ]'),
    ('brio:1', 65.0, 'Brio [สเปก]'), ('BNO055 Adafruit', 3.0, '[สเปก]'), ('PCA9685 Adafruit', 9.0, '[สมมติ]'),
    ('MDD3A Cytron', 40.0, '[สมมติ]'), ('Fan 40x40', 15.0, '[สมมติ]'), ('KCD4_ROCKET_SWITCH', 10.0, '[สมมติ]'),
]
BODY_FIXED = [  # (คำใน body, กรัม, ที่มา)
    ('LiPo 3S 5200', 387.0, '[จริง Joo ฉลาก]'), ('Raspberry Pi 5 board', 65.0, 'Pi 5 + cooler [สเปก]'),
    ('XL4015 (6V motor rail) PCB', 25.0, 'XL4015 + ฮีตซิงก์ + จอ [สมมติ]'),
    ('MINI560 buck', 5.0, '[สมมติ]'), ('Power board perfboard', 15.0, 'แผ่นปรุ + ขั้ว + R [สมมติ]'), ('Power board screw terminals', 0.0, 'รวมในแผ่น'), ('Brush MOSFET module', 8.0, '[สมมติ]'), ('Mini360 buck', 2.0, '[สมมติ]'), ('ESP32 expansion board', 25.0, 'ESP32 + บอร์ดขยาย [สมมติ]'), ('ESP32 DevKit', 0.0, 'รวมในบอร์ดขยาย'), ('ESP32 board port-edge', 0.0, 'รวมในบอร์ดขยาย'),
    ('brush square end', 0.0, 'รวมในแปรง'), ('brush', 45.0, 'แปรงเดิม [สมมติ]'), ('bearing head', 5.0, '[สมมติ]'),
    ('N20 body', 10.0, '[สเปก]'), ('N20 shaft', 0.0, 'รวมใน N20'),
    ('ToF VL53L', 1.5, '[สเปก]'), ('TCRT5000', 1.0, '[สเปก]'), ('foam tape', 0.0, 'ไม่นับ'),
    ('E-stop base', 25.0, '[สมมติ]'), ('E-stop head', 5.0, '[สมมติ]'), ('Status LED', 0.3, '[สมมติ]'),
    ('caster ball', 16.0, 'เหล็ก Ø15.88 [สมมติ]'), ('caster cup', 10.0, 'ถ้วยปั๊ม [สมมติ]'), ('caster flange', 8.7, 'เหล็ก 50x31x1 [ปริมาตร]'),
    ('XT60 pair', 15.0, '[สมมติ]'), ('C1 1000uF', 5.0, '[สมมติ]'), ('servo plugs', 2.0, '[สมมติ]'),
    ('IN screw terminal', 2.0, '[สมมติ]'), ('OUT screw terminal', 2.0, '[สมมติ]'), ('parts envelope', 0.0, 'รวมใน PCB'),
    ('XL4015', None, ''),
]
BRASS_KEYS = ('standoff', 'heat-set')
STEEL_KEYS = ('M3', 'M2.5', 'nut', 'bolt', 'thumb screw', 'screw')
WHEEL = {11.557: (12.0, 'ดุมล้อ [สเปก]'), 21.824: (23.0, 'ยาง [สเปก]'), 1.793: (1.793 * BRASS, 'coupling ทองเหลือง')}

rows = []
for ln in open(os.path.join(os.path.dirname(__file__), '..', '..', 'cad', 'bridge', 'results', '218_bodies_for_cg_v105.log'), encoding='utf-8', errors='replace'):
    if not ln.startswith('ROW|'):
        continue
    f = ln.rstrip('\n').split('|')
    rows.append(dict(path=f[1], comp=f[2], body=f[3], v=float(f[6]), x=float(f[7]), y=float(f[8]), z=float(f[9])))
assert len(rows) == 374, len(rows)


def build(k):
    ks, kh, kt = k
    P, used = [], set()
    # 1) ชิ้นซื้อทั้ง occurrence
    for pre, g, src in OCC_FIXED:
        grp = [r for r in rows if r['path'].startswith(pre) and r['v'] > 0]
        if not grp:
            raise SystemExit('ไม่พบ occurrence ' + pre)
        V = sum(r['v'] for r in grp)
        P.append((pre, g, src, *(sum(r['v'] * r[a] for r in grp) / V for a in 'xyz')))
        used.update(id(r) for r in [r for r in rows if r['path'].startswith(pre)])
    for r in rows:
        if id(r) in used:
            continue
        b, c, v = r['body'], r['comp'], r['v']
        pos = (r['x'], r['y'], r['z'])
        if b in STRUCT: m, t = v * PETG * ks, 'PETG โครงสร้าง'
        elif b.startswith('Cover_Post_'): m, t = v * PETG * ks, 'PETG โครงสร้าง'
        elif b in SHELL: m, t = v * PETG * kh, 'PETG เปลือก'
        elif b in TRIM: m, t = v * PETG * kt, 'PETG ตกแต่ง'
        elif b in SOLID: m, t = v * PETG, 'PETG 100%'
        elif b.startswith('Old PanTilt'): m, t = v * PLA * ks, 'ของเดิม PLA [สมมติ]'
        elif b.startswith('Motor_Bracket'): m, t = 15.0, 'bracket เหล็ก [สเปก ร้าน]'
        elif b == 'Body1' and round(v, 3) in WHEEL: m, t = WHEEL[round(v, 3)]
        else:
            for key, g, src in BODY_FIXED:
                if key in b:
                    if g is None:
                        raise SystemExit('ไม่รู้มวล XL4015 body: ' + b)
                    m, t = g, src
                    break
            else:
                if any(kk in b or kk in c for kk in BRASS_KEYS): m, t = v * BRASS, 'ทองเหลือง ตามปริมาตร'
                elif any(kk in b or kk in c for kk in STEEL_KEYS): m, t = v * STEEL, 'เหล็ก ตามปริมาตร'
                else: raise SystemExit('ไม่รู้มวล: %s / %s / %s' % (r['path'], c, b))
        if m > 0:
            P.append((c + '/' + b, m, t, *pos))
    P += [('สายไฟ', 40.0, '[สมมติ]', 125, 140, 45), ('ฟิวส์ + กล่อง (ยังไม่อยู่ในแบบ)', 10.0, '[สมมติ]', 117, 226, 58),
          ]
    return P


def report(label, P):
    M = sum(p[1] for p in P)
    cx, cy, cz = (sum(p[1] * p[i] for p in P) / M for i in (3, 4, 5))
    h, b = cz - GROUND, cy - AXLE
    c = b / (CASTER - AXLE)
    print(f"{label}:\n   มวล {M:.0f} g, CG x {cx:.1f} (เยื้อง {cx-125:+.1f}), y {cy:.1f} (หลังแกน {b:.1f}), สูงจากพื้น {h:.1f} mm")
    print(f"   ล้อขับ {100*(1-c):.0f} % ({M*(1-c)/2:.0f} g/ล้อ) / ล้อประคอง {100*c:.0f} % ({M*c:.0f} g); หน่วงได้ก่อนหน้าทิ่ม {9.81*b/h:.2f} m/s²; "
          f"เลี้ยวได้ก่อนล้มข้าง {9.81*(TRACK/2-abs(cx-125))/h:.1f} m/s²")
    return M, cx, cy, cz


report('ชิ้นพิมพ์ทึบทั้งหมด (หนักสุด)', build((1.0, 1.0, 1.0)))
P2 = build((0.7, 0.8, 0.85))
report('พิมพ์จริง [สมมติ k: โครงสร้าง 0.7, เปลือก 0.8, ตกแต่ง 0.85]', P2)
print('\nมวลตามกลุ่ม (พิมพ์จริง):')
grp = collections.Counter()
for (n, m, t, x, y, z) in P2:
    key = t if (t.startswith('PETG') or t.startswith('ของเดิม') or 'ตามปริมาตร' in t) else n.split('/')[-1][:40]
    grp[key] += m
for k, v in grp.most_common(14):
    print(f'  {k}: {v:.0f} g')
