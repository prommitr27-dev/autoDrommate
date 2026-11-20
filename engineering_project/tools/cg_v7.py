"""CG v7 (2026-11-20): ตำแหน่ง (centroid) ทุกชิ้นจาก Fusion จริง (job 105 → fusion_bodies_105.csv), มวลจากตารางด้านล่าง
ชิ้นพิมพ์: ปริมาตร x ความหนาแน่น x สัดส่วนเนื้อที่พิมพ์จริง k (สมมติ ต้องยืนยันด้วย slicer)
ชิ้นซื้อ: มวลสเปก/สมมติ วางที่ centroid ของชิ้นจำลองใน Fusion (ชิ้นจำลองตัน → centroid ใกล้เคียงของจริง)
ช่องร้อยสาย (job 106) ลดเนื้อชั้นบน 3.3 cm³ → ~4 g ไม่นับ"""
import os, sys
AXLE, CASTER, TRACK, GROUND = 110.0, 230.0, 213.0, -10.0
PETG, PLA, BRASS, STEEL, NDFEB = 1.27, 1.24, 8.5, 7.85, 7.5
rows = {}
for ln in open(os.path.join(os.path.dirname(__file__), 'fusion_bodies_105.csv'), encoding='utf-8'):
    if ln.startswith('#') or not ln.strip():
        continue
    n, b, lk, v, x, y, z = ln.strip().split('|')
    rows.setdefault(n, []).append((float(v), float(x), float(y), float(z)))
used = set()


def item(name, mass_fn, tag):
    out = []
    for n, lst in rows.items():
        if n == name or (name.endswith('*') and n.startswith(name[:-1])):
            used.add(n)
            for (v, x, y, z) in lst:
                out.append((n, mass_fn(v), x, y, z, tag))
    if not out:
        raise SystemExit('ไม่พบ ' + name)
    return out


def build(k_struct, k_shell, k_trim):
    P = []
    pr = lambda k, d=PETG: (lambda v: v * d * k)
    fixed = lambda g: (lambda v: g)
    for n in ('Floor_A', 'Floor_B', 'Deck_Front', 'Deck_Rear', 'Brush_Head_Holder', 'Brush_Motor_Holder_N20', 'Brush_Adapter',
              'Debris_Tray', 'Brush_Guard', 'Motor_Bracket_L', 'Motor_Bracket_R'):
        if n.startswith('Motor_Bracket'):
            P += item(n, fixed(15.0), 'bracket เหล็กซื้อ 15 g [สเปก ร้าน]')
        else:
            P += item(n, pr(k_struct), 'PETG โครงสร้าง k=%.2f' % k_struct)
    for n in ('Skirt_*', 'Battery_Door', 'Cover_Front', 'Cover_Rear'):
        P += item(n, pr(k_shell), 'PETG เปลือก k=%.2f' % k_shell)
    for n in ('Face_Plate', 'Front_Grille', 'Fender_*', 'Wheel_Liner_*', 'Fan_Cover'):
        P += item(n, pr(k_trim), 'PETG ตกแต่ง infill 10%% k=%.2f' % k_trim)
    for n in ('Eye_*', 'Stripe_*'):
        P += item(n, pr(1.0), 'PETG 100%')
    for n in ('PanTilt SERVO BASE', 'PanTilt SERVO FRAME', 'PanTilt BASE COVER*'):
        P += item(n, pr(k_struct, PLA), 'ของเดิม PLA [สมมติ วัสดุ] k=%.2f' % k_struct)
    P += item('wheel hub*', fixed(12.0), 'ล้อ 35 g/ข้าง [สเปก] แบ่งดุม 12')
    P += item('wheel tyre*', fixed(23.0), 'ล้อ 35 g/ข้าง [สเปก] แบ่งยาง 23')
    P += item('wheel coupling*', pr(1.0, BRASS), 'ทองเหลือง')
    P += item('Motor L', fixed(95.0), '[สเปก]') + item('Motor R', fixed(95.0), '[สเปก]')
    P += item('Motor M2.5*', pr(1.0, STEEL), 'เหล็ก')
    P += item('Standoff', pr(1.0, BRASS), 'ทองเหลือง')
    P += item('LiPo', fixed(175.0), '[สเปก]')
    P += item('Caster', fixed(25.0), '[สมมติ]')
    P += item('RPi5', fixed(65.0), 'Pi 5 + cooler [สเปก]')
    P += item('MDD3A', fixed(40.0), '[สมมติ]')
    P += item('XL4005', fixed(12.0), '[สมมติ]') + item('MINI560*', fixed(5.0), '[สมมติ]') + item('Mini360', fixed(2.0), '[สมมติ]')
    P += item('ESP32', fixed(25.0), 'ESP32 + บอร์ดขยาย [สมมติ]')
    P += item('Brush roller', fixed(45.0), 'แปรงเดิม [สมมติ]') + item('Brush bearing head', fixed(5.0), '[สมมติ]')
    P += item('N20', fixed(10.0), '[สเปก N20 ~10 g]')
    P += item('Tray screws', pr(1.0, STEEL), 'เหล็ก') + item('Tray inserts', pr(1.0, BRASS), 'ทองเหลือง')
    P += item('IMU', fixed(3.0), '[สเปก]') + item('ToF x4', fixed(4 * 1.0), '[สเปก Pololu ~1 g]')
    P += item('door magnets x4', pr(1.0, NDFEB), 'NdFeB') + item('cover magnets x16', pr(1.0, NDFEB), 'NdFeB')
    P += item('Brio nav', fixed(65.0), '[สเปก]') + item('Fan', fixed(15.0), '[สมมติ]') + item('E-stop', fixed(30.0), '[สมมติ]')
    P += item('fender heat-sets x4', pr(1.0, BRASS), 'ทองเหลือง')
    P += item('MG996R pan', fixed(55.0), '[สเปก]')
    P += item('Tilt group', fixed(55.0 + 30.0), 'MG996R 55 [สเปก] + แขน U 30 [สมมติ]; ตำแหน่ง [สมมติ]')
    P += item('Brio OCR', fixed(65.0), '[สเปก]; ตำแหน่ง [สมมติ]')
    P += [('สายไฟ', 25.0, 125, 125, 40, '[สมมติ]'), ('น็อต M3/heat-set อื่น ~50 ตัว', 40.0, 125, 125, 40, '[สมมติ]')]
    return P


def report(label, P):
    M = sum(p[1] for p in P)
    cx, cy, cz = (sum(p[1] * p[i] for p in P) / M for i in (2, 3, 4))
    h, b = cz - GROUND, cy - AXLE
    c = b / (CASTER - AXLE)
    print(f"{label}: มวล {M:.0f} g, CG x {cx:.1f} (เยื้อง {cx-125:+.1f}), y {cy:.1f} (หลังแกน {b:.1f}), สูงจากพื้น {h:.1f} mm")
    print(f"   ล้อขับ {100*(1-c):.0f} % / ล้อประคอง {100*c:.0f} %; หน่วงได้ก่อนหน้าทิ่ม {9.81*b/h:.2f} m/s²; "
          f"เลี้ยวได้ก่อนล้มข้าง {9.81*(TRACK/2-abs(cx-125))/h:.1f} m/s²")
    return M, cx, cy, cz


P = build(1.0, 1.0, 1.0)
report('ชิ้นพิมพ์ทึบทั้งหมด (หนักสุด)', P)
P2 = build(0.7, 0.8, 0.85)
M, cx, cy, cz = report('พิมพ์จริง [สมมติ k: โครงสร้าง 0.7, เปลือก 0.8, ตกแต่ง 0.85 เพราะผนังบางเกือบทั้งชิ้นเป็นเส้นรอบ]', P2)
missing = set(rows) - used
if missing:
    print('ไม่ได้นับ:', missing)
# ทดสอบความไว: ชุดเอียง + Brio OCR สูงกว่าที่สมมติ 30 mm
P3 = [(n, m, x, y, z + (30 if n in ('Tilt group', 'Brio OCR') else 0), t) for (n, m, x, y, z, t) in P2]
report('ถ้าชุดเอียง + Brio OCR สูงกว่าสมมติ 30 mm', P3)
print('\nมวลตามกลุ่ม (พิมพ์จริง):')
grp = {}
for (n, m, x, y, z, t) in P2:
    k = t.split(' ')[0] if t.startswith('PETG') or t.startswith('ของเดิม') else n
    grp[k] = grp.get(k, 0) + m
for k, v in sorted(grp.items(), key=lambda kv: -kv[1])[:12]:
    print(f'  {k}: {v:.0f} g')
