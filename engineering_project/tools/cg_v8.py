"""CG v8 (2026-11-25): หลังยกชั้นบน +5 mm, แบต BEAT 3S 5200 (387 g), ชุดเซนเซอร์ AGV
ตำแหน่งทุกชิ้นจาก Fusion job 126 (fusion_bodies_126_raw.txt, 131 body รวมชิ้นที่ซ่อน), มวลตามกติกาเดียวกับ cg_v7
ชิ้นพิมพ์: ปริมาตร x ความหนาแน่น x k (สัดส่วนเนื้อจริง [สมมติ] ต้องยืนยันด้วย slicer); ชิ้นซื้อ: มวลสเปก/สมมติ ที่ centroid ของ dummy
ไม่นับ: Brio หน้า (ยังไม่ติด)"""
import os
AXLE, CASTER, TRACK, GROUND = 110.0, 230.0, 213.0, -10.0
PETG, PLA, BRASS, STEEL, NDFEB = 1.27, 1.24, 8.5, 7.85, 7.5
STRUCT = ('Floor_A', 'Floor_B', 'Deck_Front', 'Deck_Rear', 'Brush_Head_Holder', 'Brush_Motor_Holder_N20', 'Brush_Adapter',
          'Debris_Tray', 'Brush_Guard')
SHELL = ('Skirt_FL', 'Skirt_FR', 'Skirt_RL', 'Skirt_RR', 'Battery_Door', 'Cover_Front', 'Cover_Rear')
TRIM = ('Face_Plate', 'Front_Grille', 'Fender_L', 'Fender_R', 'Wheel_Liner_L', 'Wheel_Liner_R', 'Fan_Cover')
SOLID = ('Eye_L', 'Eye_R', 'Stripe_L', 'Stripe_R')
FIXED = [  # (คำในชื่อ body, กรัม, ที่มา)
    ('LiPo 3S 5200', 387.0, '[จริง Joo ฉลาก]'),
    ('Raspberry Pi 5 board', 65.0, 'Pi 5 + cooler [สเปก]'),
    ('MDD3A motor driver', 40.0, '[สมมติ]'),
    ('XL4005', 12.0, '[สมมติ]'), ('MINI560', 5.0, '[สมมติ]'), ('Mini360', 2.0, '[สมมติ]'),
    ('ESP32 expansion', 25.0, 'ESP32 + บอร์ดขยาย [สมมติ]'),
    ('brush', 45.0, 'แปรงเดิม [สมมติ]'), ('bearing head', 5.0, '[สมมติ]'), ('N20 body', 10.0, '[สเปก N20 ~10 g]'),
    ('ToF VL53L1X', 1.0, '[สเปก Pololu ~1 g]'), ('TCRT5000', 1.0, '[สเปก]'), ('BNO055 breakout', 3.0, '[สเปก]'),
    ('Fan 40x40', 15.0, '[สมมติ]'), ('E-stop body', 25.0, '[สมมติ]'), ('E-stop head', 5.0, '[สมมติ]'),
    ('MG996R pan body', 55.0, '[สเปก]'), ('Tilt group', 85.0, 'MG996R 55 [สเปก] + แขน U 30 [สมมติ]'),
    ('Brio OCR', 65.0, '[สเปก]'), ('CY-15A ball', 16.0, '[สมมติ] เหล็ก Ø15.88'), ('CY-15A cup', 7.0, '[สมมติ]'),
    ('CY-15A flange', 2.0, '[สมมติ]'), ('XT60 pair', 15.0, 'XT60 คู่ + สาย 12AWG [สมมติ]'),
    ('KCD4 body', 10.0, '[สมมติ]'), ('Fuse holder', 10.0, '[สมมติ]'),
    ('perfboard', 8.0, '[สมมติ]'), ('cap 1000uF', 5.0, '[สมมติ]'), ('servo headers', 2.0, '[สมมติ]'),
]
SKIP = ('Brio front camera', 'foam tape', 'KCD4 bezel', 'pan tab', 'brush square end', 'N20 shaft')
VOL_MAT = [('standoff', BRASS), ('heat-set', BRASS), ('magnet', NDFEB), ('thumb screw', STEEL), ('M2.5 x 16', STEEL)]

rows = []
for ln in open(os.path.join(os.path.dirname(__file__), 'fusion_bodies_126_raw.txt'), encoding='utf-8', errors='replace'):
    if not ln.startswith('ROW|'):
        continue
    f = ln.rstrip('\n').split('|')
    comp, body, v = f[2], f[3], float(f[6])
    x, y, z = float(f[7]), float(f[8]), float(f[9])
    rows.append((comp, body, v, x, y, z))
assert len(rows) == 131, len(rows)


def mass(comp, body, v, k):
    ks, kh, kt = k
    if body in STRUCT: return v * PETG * ks, 'PETG โครงสร้าง'
    if body in SHELL: return v * PETG * kh, 'PETG เปลือก'
    if body in TRIM: return v * PETG * kt, 'PETG ตกแต่ง'
    if body in SOLID: return v * PETG, 'PETG 100%'
    if body.startswith('Old PanTilt'): return v * PLA * ks, 'ของเดิม PLA [สมมติ]'
    if body.startswith('Motor_Bracket'): return 15.0, 'bracket เหล็ก [สเปก ร้าน]'
    if comp.startswith('Motor_25GA370'): return 95.0, 'มอเตอร์ [สเปก]'
    if body == 'Body1':  # ล้อ (ชื่อจีนใน STEP ที่ link มา) แยกด้วยปริมาตร
        if abs(v - 11.557) < 0.01: return 12.0, 'ดุมล้อ'
        if abs(v - 21.824) < 0.01: return 23.0, 'ยาง'
        if abs(v - 1.793) < 0.01: return v * BRASS, 'coupling ทองเหลือง'
    for key, mat in VOL_MAT:
        if key in body or key in comp: return v * mat, 'ตามปริมาตร'
    for key in SKIP:
        if key in body: return 0.0, 'ไม่นับ'
    for key, g, src in FIXED:
        if key in body: return g, src
    raise SystemExit('ไม่รู้มวล: %s / %s' % (comp, body))


def build(k):
    P = [(c + '/' + b, *mass(c, b, v, k), x, y, z) for (c, b, v, x, y, z) in rows]
    P = [(n, m, t, x, y, z) for (n, m, t, x, y, z) in P if m > 0]
    P += [('สายไฟ', 30.0, '[สมมติ]', 125, 140, 40), ('น็อต M3/M2 อื่น ~60 ตัว', 45.0, '[สมมติ]', 125, 125, 40)]
    return P


def report(label, P):
    M = sum(p[1] for p in P)
    cx, cy, cz = (sum(p[1] * p[i] for p in P) / M for i in (3, 4, 5))
    h, b = cz - GROUND, cy - AXLE
    c = b / (CASTER - AXLE)
    print(f"{label}:\n   มวล {M:.0f} g, CG x {cx:.1f} (เยื้อง {cx-125:+.1f}), y {cy:.1f} (หลังแกน {b:.1f}), สูงจากพื้น {h:.1f} mm")
    print(f"   ล้อขับ {100*(1-c):.0f} % ({M*(1-c)/2:.0f} g/ล้อ) / ล้อประคอง {100*c:.0f} %; หน่วงได้ก่อนหน้าทิ่ม {9.81*b/h:.2f} m/s²; "
          f"เลี้ยวได้ก่อนล้มข้าง {9.81*(TRACK/2-abs(cx-125))/h:.1f} m/s²")
    return M, cx, cy, cz


report('ชิ้นพิมพ์ทึบทั้งหมด (หนักสุด)', build((1.0, 1.0, 1.0)))
P2 = build((0.7, 0.8, 0.85))
report('พิมพ์จริง [สมมติ k: โครงสร้าง 0.7, เปลือก 0.8, ตกแต่ง 0.85]', P2)
P3 = [(n, m, t, x, y, z + (30 if ('Tilt group' in n or 'Brio OCR' in n) else 0)) for (n, m, t, x, y, z) in P2]
report('ถ้าชุดเอียง + Brio OCR สูงกว่าสมมติ 30 mm', P3)
P4 = P2 + [('Brio หน้า (ถ้าติดเพิ่ม)', 65.0, '[สเปก]', 125.0, 23.2, 95.5)]
report('ถ้าติด Brio หน้าเพิ่ม', P4)
print('\nมวลตามกลุ่ม (พิมพ์จริง):')
grp = {}
for (n, m, t, x, y, z) in P2:
    k = t if t.startswith('PETG') or t.startswith('ของเดิม') else ('มอเตอร์ + ล้อ' if n.split('/')[-1] == 'Body1' else n.split('/')[-1])
    grp[k] = grp.get(k, 0) + m
for k, v in sorted(grp.items(), key=lambda kv: -kv[1])[:12]:
    print(f'  {k}: {v:.0f} g')
