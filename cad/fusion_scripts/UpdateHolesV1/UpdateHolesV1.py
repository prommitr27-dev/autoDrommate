# autoDrommate — แก้ขนาดรู M3 ในแบบที่มีอยู่: 3.4 → 3.2 (Joo ใช้ประจำ 3.1-3.2 [จริง], 2026-11-14)
# - พารามิเตอร์ bolt_d (พื้น A/B, ชั้นบน, รู bracket) → 3.2 mm
# - วงกลม Ø3.4 ทุกวงในสเก็ตช์ของ Floor_*/Deck_* (รูวาดเป็นตัวเลขตายตัว ไม่ผูก bolt_d) → Ø3.2; รันซ้ำได้
import traceback
import adsk.core
import adsk.fusion

NEW_D = 3.2


def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        design = adsk.fusion.Design.cast(app.activeProduct)
        msg = []
        p = design.userParameters.itemByName('bolt_d')
        if p:
            old = p.expression
            p.expression = '%.1f mm' % NEW_D
            msg.append('bolt_d: %s → %s' % (old, p.expression))
        else:
            msg.append('ไม่พบพารามิเตอร์ bolt_d')
        n = 0
        for comp in design.allComponents:
            if not (comp.name.startswith('Floor_') or comp.name.startswith('Deck_')):
                continue
            for i in range(comp.sketches.count):
                sk = comp.sketches.item(i)
                if True:   # ทุกสเก็ตช์ในพื้น/ชั้นบน: วงกลม Ø3.4 พอดีเท่านั้น (หมุด 3.1, หัวจม 6.3, insert 5.6, ถ้วย 29 ไม่โดน)
                    for j in range(sk.sketchCurves.sketchCircles.count):
                        c = sk.sketchCurves.sketchCircles.item(j)
                        if abs(c.radius - 0.17) < 1e-4:
                            c.radius = NEW_D / 20.0
                            n += 1
        msg.append('วงกลม Ø3.4 → Ø3.2 ในพื้น/ชั้นบน: แก้ %d วง' % n)
        hl = design.timeline.count
        bad = []
        for i in range(hl):
            it = design.timeline.item(i)
            try:
                if it.healthState != adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState:
                    bad.append('%d %s' % (i, it.name))
            except Exception:
                pass
        msg.append('timeline ไม่ปกติ: ' + (', '.join(bad) if bad else 'ไม่มี'))
        if not globals().get('BRIDGE'):
            ui.messageBox('\n'.join(msg))
    except Exception:
        if ui:
            ui.messageBox('ผิดพลาด:\n{}'.format(traceback.format_exc()))
