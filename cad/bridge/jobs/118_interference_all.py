# งาน 118 (2026-11-25): อ่านอย่างเดียว ตรวจชนทุก body รวมชิ้นที่ซ่อนอยู่ (Deck_Rear, Cover_Front, Cover_Rear) หลังยกชั้น — ไม่ save
import traceback
app = adsk.core.Application.get()
design = adsk.fusion.Design.cast(app.activeProduct)
root = design.rootComponent
ok_all = True
if ok_all:
    # ตรวจชน
    try:
        bodies = adsk.core.ObjectCollection.create()
        names = {}
        for occ in root.allOccurrences:
            for i in range(occ.bRepBodies.count):
                b = occ.bRepBodies.item(i)
                if b.isSolid:
                    bodies.add(b)
        for i in range(root.bRepBodies.count):
            b = root.bRepBodies.item(i)
            if b.isSolid:
                bodies.add(b)
        print('ตรวจชน %d bodies' % bodies.count)
        ii = design.createInterferenceInput(bodies)
        try:
            ii.areCoincidentFacesIncluded = False
        except Exception:
            pass
        res = design.analyzeInterference(ii)

        def nm(e):
            try:
                oc = e.assemblyContext
                return (oc.component.name if oc else e.parentComponent.name) + ' / ' + e.name
            except Exception:
                return str(e)
        rows = []
        for j in range(res.count):
            r = res.item(j)
            try:
                v = r.interferenceBody.volume * 1000.0
            except Exception:
                v = -1
            rows.append((v, nm(r.entityOne), nm(r.entityTwo)))
        rows.sort(reverse=True)
        print('ชนทั้งหมด %d คู่' % len(rows))
        for (v, a, b) in rows:
            print('  %.1f mm3 | %s  x  %s' % (v, a, b))
    except Exception:
        print('[interference failed]\n' + traceback.format_exc())

