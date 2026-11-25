# งาน 119 (2026-11-25, Joo สั่ง: "dummy ต่างๆใส่ชื่อด้วยว่าคืออะไร"): ตั้งชื่อ body ที่ยังชื่อ BodyN ให้บอกว่าคืออะไร → save
# ไม่แก้รูปทรง แก้แค่ชื่อ; ไม่แตะชิ้น linked (ล้อ/มอเตอร์ของ Joo)
# + กล้องหน้า: Joo 2026-11-25 ใช้กล้องตัวเดียวก่อน → ชื่อ dummy กล้องหน้าบอกว่ายังไม่ติด
import re, traceback
app = adsk.core.Application.get()
design = adsk.fusion.Design.cast(app.activeProduct)
root = design.rootComponent


def bbox(b):
    bb = b.boundingBox
    return (bb.minPoint.x * 10, bb.maxPoint.x * 10, -bb.maxPoint.y * 10, -bb.minPoint.y * 10, bb.minPoint.z * 10, bb.maxPoint.z * 10)


def at(b):
    x0, x1, y0, y1, z0, z1 = bbox(b)
    return '@(%.0f,%.0f)' % ((x0 + x1) / 2, (y0 + y1) / 2)


def linked(o):
    while o is not None:
        try:
            if o.isReferencedComponent:
                return True
        except Exception:
            pass
        o = o.assemblyContext
    return False


def name_for(cn, b, bodies):
    x0, x1, y0, y1, z0, z1 = bbox(b)
    big = max(bodies, key=lambda q: q.volume)
    if cn.startswith('Standoffs_M3x45'):
        return 'standoff M3x45 brass F-F ' + at(b)
    if cn.startswith('Caster_CY-15A'):
        if z1 - z0 < 2:
            return 'CY-15A flange 50x35x0.8'
        if z0 < -9:
            return 'CY-15A ball D15.88'
        return 'CY-15A cup D27'
    if cn.startswith('RPi5 board'):
        return 'Raspberry Pi 5 board 85x56' if b == big else 'Pi 5 standoff M2.5 h6 ' + at(b)
    if cn.startswith('MDD3A'):
        return 'MDD3A motor driver board 48.3x41.7' if b == big else 'MDD3A standoff M3 h6 ' + at(b)
    if cn.startswith('Upper deck boards'):
        if x0 > 150 and (z1 - z0) < 3:
            return 'ESP32 expansion board 53.4x68.2'
        if x0 > 150:
            return 'ESP32 standoff M3 h8 ' + at(b)
        if y0 < 20:
            return 'XL4005 buck (6V motor rail) 43x21'
        if y0 < 50:
            return 'MINI560 buck (5V Pi 5) 33x18'
        if y0 < 90:
            return 'MINI560 buck (5V servos) 33x18'
        return 'Mini360 buck (ESP32) 17x11'
    if len(bodies) == 1:
        return re.sub(r'\s*v\d+$', '', cn.split(':')[0])
    return None


done = []
try:
    for occ in root.allOccurrences:
        if linked(occ):
            continue
        c = occ.component
        bodies = [c.bRepBodies.item(i) for i in range(c.bRepBodies.count)]
        for b in bodies:
            if not re.match(r'^Body\d+$', b.name):
                continue
            n = name_for(c.name, b, bodies)
            if n:
                old = b.name
                b.name = n
                done.append('%s / %s → %s' % (c.name, old, b.name))
            else:
                done.append('%s / %s → (ไม่รู้ชื่อ ข้าม)' % (c.name, b.name))
        for b in bodies:
            if b.name.startswith('Brio nav') and 'not fitted' not in b.name:
                b.name = 'Brio front camera 102x27x26.5 [optional 2nd camera, not fitted yet]'
                done.append('%s / Brio nav → %s' % (c.name, b.name))
        if c.name == 'Upper deck boards v4 (dummies)':
            c.name = 'Upper deck boards v4 (dummy: XL4005, MINI560 x2, Mini360, ESP32)'
            done.append('component → ' + c.name)
    print('\n'.join(done))
    print('รวม %d รายการ' % len(done))
    app.activeDocument.save('autoDrommate: name dummy bodies (119)')
    print('saved')
except Exception:
    print('[ERROR] ไม่ save\n' + traceback.format_exc())
# รายชื่อ body ทั้งหมดหลังแก้ (เช็กว่าไม่เหลือ BodyN ที่ไม่ใช่ชิ้น linked)
left = []
for occ in root.allOccurrences:
    c = occ.component
    for i in range(c.bRepBodies.count):
        b = c.bRepBodies.item(i)
        if re.match(r'^Body\d+$', b.name):
            left.append('%s / %s%s' % (c.name, b.name, ' (linked)' if linked(occ) else ''))
print('ยังชื่อ BodyN: %d' % len(left))
for s in left:
    print('  ' + s)
