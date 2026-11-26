# autoDrommate — ใส่สีแยกประเภทชิ้น (Joo 2026-11-14: ชิ้นจำลองแทนของจริงต้องสีต่างออกไป) รันซ้ำได้
#   ฟ้าอ่อน  = ชิ้นที่เราพิมพ์เอง (ต้องทำได้จริง)
#   เทาเข้ม = ชิ้นตกแต่ง infill 10% (แผ่นหน้า กระจังหน้า ซุ้มล้อ ฝาพัดลม), ฟ้าสด = ตา/แถบ (2026-11-20)
#   ส้ม      = ชิ้นจำลองแทนของซื้อ/ของเดิม (ขนาดคร่าว ๆ ไว้เช็กชน ไม่ใช่ชิ้นที่จะผลิต)
#   ชิ้น linked ของ Joo (ล้อ, มอเตอร์) ไม่แตะ
import traceback
import adsk.core
import adsk.fusion

PRINTED = ('AD printed PETG', (150, 190, 230), ['Floor_A', 'Floor_B', 'Deck_Front', 'Deck_Rear', 'Brush_Head_Holder', 'Brush_Motor_Holder', 'Brush_Adapter', 'Debris_Tray', 'Brush_Guard', 'Cover_Front', 'Cover_Rear', 'Skirt_', 'Battery_Door', 'Wheel_Liner_', 'Old PanTilt SERVO', 'Old PanTilt BASE COVER', 'old_pantilt_'])
DECOR = ('AD printed decor 10% infill', (55, 60, 70), ['Face_Plate', 'Front_Grille', 'Fender_', 'Fan_Cover'])
ACCENT = ('AD printed accent 10% infill', (60, 190, 240), ['Eye_', 'Stripe_'])
DUMMY = ('AD stand-in (not a made part)', (240, 140, 30), ['LiPo_3S_2200', 'Caster_CY-15A', 'RPi5 board', 'MDD3A', 'Upper deck boards', 'Brush D40x150', 'Standoffs_M3x40', 'Motor_Bracket', 'Tray screws', 'IMU BNO085', 'Cover parts', 'Skirt parts', 'Trim parts', 'Old PanTilt parts', 'Power parts', 'Servo hub', 'PCA9685'])


def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        design = adsk.fusion.Design.cast(app.activeProduct)
        root = design.rootComponent

        base = None
        for i in range(app.materialLibraries.count):
            lib = app.materialLibraries.item(i)
            for j in range(lib.appearances.count):
                a = lib.appearances.item(j)
                if 'Plastic' in a.name and 'Matte' in a.name:
                    for k in range(a.appearanceProperties.count):
                        if adsk.core.ColorProperty.cast(a.appearanceProperties.item(k)):
                            base = a
                            break
                if base:
                    break
            if base:
                break
        if base is None:
            raise RuntimeError('ไม่พบ appearance ตั้งต้น (Plastic - Matte)')

        def get_app(name, rgb):
            a = design.appearances.itemByName(name)
            if a is None:
                a = design.appearances.addByCopy(base, name)
            for k in range(a.appearanceProperties.count):
                cp = adsk.core.ColorProperty.cast(a.appearanceProperties.item(k))
                if cp:
                    cp.value = adsk.core.Color.create(rgb[0], rgb[1], rgb[2], 255)
                    break
            return a

        def linked(o):
            while o is not None:
                try:
                    if o.isReferencedComponent:
                        return True
                except Exception:
                    pass
                o = o.assemblyContext
            return False

        counts, skipped = {}, []
        for (aname, rgb, prefixes) in (PRINTED, DECOR, ACCENT, DUMMY):
            ap = get_app(aname, rgb)
            n = 0
            for occ in root.allOccurrences:
                cn = occ.component.name
                if not any(cn.startswith(p) for p in prefixes):
                    continue
                if linked(occ):
                    skipped.append(cn)
                    continue
                for i in range(occ.component.bRepBodies.count):
                    occ.component.bRepBodies.item(i).appearance = ap
                    n += 1
            counts[aname] = n
        other = []
        allp = PRINTED[2] + DECOR[2] + ACCENT[2] + DUMMY[2]
        for occ in root.allOccurrences:
            cn = occ.component.name
            if not any(cn.startswith(p) for p in allp) and occ.component.bRepBodies.count and cn not in other:
                other.append(cn + (' [linked]' if linked(occ) else ''))
        msg = '\n'.join('%s: %d body' % kv for kv in counts.items()) + '\nไม่ได้ใส่สี: ' + (', '.join(other) if other else 'ไม่มี')
        globals()['LAST_MSG'] = msg
        if not globals().get('BRIDGE'):
            ui.messageBox(msg)
    except Exception:
        if globals().get('BRIDGE'):
            raise
        if ui:
            ui.messageBox('ผิดพลาด:\n{}'.format(traceback.format_exc()))
