# temp tool: check / place wheels and add revolute joints. mode from mode.txt next to this file
# modes: check | fix | joints | rot <deg>
import os, math, traceback
import adsk.core, adsk.fusion

HERE = os.path.dirname(os.path.abspath(__file__))
AX_Y, AX_Z = -110.0, 24.0          # mm, wheel axis
IN_L, IN_R = 27.0, 223.0           # wheel inner faces


def cy15(app, log):
    found = []

    def walk(folder, path):
        for f in folder.dataFiles:
            if f.name.startswith('BASE') or 'CY' in f.name.upper():
                log('file: %s/%s v%s' % (path, f.name, f.versionNumber))
            if f.name == 'BASE (Assembly)' or 'CY 15A' in f.name:
                found.append(f)
        for sf in folder.dataFolders:
            walk(sf, path + '/' + sf.name)
    for proj in app.data.dataProjects:
        log('project: ' + proj.name)
        if proj.name in ('Robotic', 'd'):
            walk(proj.rootFolder, proj.name)
    if not found:
        log('BASE (Assembly) not found')
        return
    prev = app.activeDocument
    doc = app.documents.open(found[0], True)
    try:
        des = adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
        root = des.rootComponent
        log('hubs: ' + ', '.join(h.name for h in app.data.dataHubs) + ' ; active=' + app.data.activeHub.name)
        log('opened ' + doc.name)
        occs = [o for o in root.allOccurrences]
        if not occs:
            class R:  # treat root itself as the part
                fullPathName = 'root'
                component = root
            occs = [R()]
        for o in occs:
            n = o.component.name if o.fullPathName != 'root' else 'CY15A-root'
            if True:
                log('== OCC %s (comp %s)' % (o.fullPathName, n))
                c = o.component
                bl = [b for b in c.bRepBodies]
                for so in c.allOccurrences:
                    bl += [b for b in so.bRepBodies]
                def mm(p):
                    return '(%.2f,%.2f,%.2f)' % (p.x * 10, p.y * 10, p.z * 10)
                for b in bl:
                    bb = b.boundingBox
                    log('  body %s bbox %s-%s size=(%.2f,%.2f,%.2f)' % (b.name, mm(bb.minPoint), mm(bb.maxPoint),
                        (bb.maxPoint.x - bb.minPoint.x) * 10, (bb.maxPoint.y - bb.minPoint.y) * 10, (bb.maxPoint.z - bb.minPoint.z) * 10))
                    for f in b.faces:
                        g = f.geometry
                        if isinstance(g, adsk.core.Sphere):
                            log('    SPHERE r=%.2f d=%.2f centre=%s' % (g.radius * 10, g.radius * 20, mm(g.origin)))
                        elif isinstance(g, adsk.core.Cylinder):
                            log('    CYL r=%.2f d=%.2f origin=%s axis=(%.2f,%.2f,%.2f) area=%.1f' % (g.radius * 10, g.radius * 20, mm(g.origin), g.axis.x, g.axis.y, g.axis.z, f.area * 100))
                        elif isinstance(g, adsk.core.Plane) and f.area * 100 > 20:
                            log('    PLANE n=(%.2f,%.2f,%.2f) at %s area=%.1f' % (g.normal.x, g.normal.y, g.normal.z, mm(f.pointOnFace), f.area * 100))
            if o.fullPathName != 'root' and o is occs[-1]:
                bb = root.boundingBox if hasattr(root, 'boundingBox') else None
                if bb:
                    log('ROOT bbox (%.2f,%.2f,%.2f)-(%.2f,%.2f,%.2f)' % (bb.minPoint.x*10, bb.minPoint.y*10, bb.minPoint.z*10, bb.maxPoint.x*10, bb.maxPoint.y*10, bb.maxPoint.z*10))
                break
        else:
            log('no CY-15A occurrence; components: ' + ', '.join(sorted(set(o.component.name for o in root.allOccurrences))))
    finally:
        doc.close(False)
        log('closed without saving; active now: ' + app.activeDocument.name)


def run(context):
    out = []
    log = out.append
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        design = adsk.fusion.Design.cast(app.activeDocument.products.itemByProductType('DesignProductType'))
        root = design.rootComponent
        mode = open(os.path.join(HERE, 'mode.txt'), encoding='utf8').read().strip()
        log('mode: ' + mode)
        if mode == 'open':
            for proj in app.data.dataProjects:
                if proj.name == 'd':
                    def find(folder):
                        for f in folder.dataFiles:
                            if f.name == 'autoDrommate chassis v1':
                                return f
                        for sf in folder.dataFolders:
                            r = find(sf)
                            if r:
                                return r
                    df = find(proj.rootFolder)
                    log('found %s latest v%s' % (df.name, df.versionNumber))
                    doc = app.documents.open(df, True)
                    log('opened ' + doc.name)
                    des = adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
                    for o in des.rootComponent.occurrences:
                        b = o.boundingBox
                        log('OCC %s z %.1f..%.1f' % (o.name, b.minPoint.z * 10, b.maxPoint.z * 10))
                    log('timeline count=%d' % des.timeline.count)
            open(os.path.join(HERE, 'result.txt'), 'w', encoding='utf8').write('\n'.join(out))
            return
        if mode == 'coupon':
            des = adsk.fusion.Design.cast(app.activeProduct)
            r = des.rootComponent
            bd = {b.name: b for b in r.bRepBodies}
            NM = {0: 'IN', 1: 'ON', 2: 'OUT'}
            for n, b in bd.items():
                x = b.boundingBox
                log('BODY %s bbox (%.1f,%.1f,%.1f)-(%.1f,%.1f,%.1f) vol=%.0f mm3' % (n, x.minPoint.x*10, x.minPoint.y*10, x.minPoint.z*10, x.maxPoint.x*10, x.maxPoint.y*10, x.maxPoint.z*10, b.volume*1000))
            def pc(b, x, y, z):
                return NM.get(b.pointContainment(adsk.core.Point3D.create(x/10.0, y/10.0, z/10.0)))
            A, B, C = bd.get('Coupon_A'), bd.get('Coupon_B'), bd.get('Coupon_C_bracket_pocket')
            for (x, y, what) in ((10, 26, 'bolt'), (30, 26, 'bolt'), (20, 34, 'dowel')):
                log('A %s (%d,%d): centre z0.5=%s z2.0=%s | B (%d,%d) centre z3.0=%s z4.5=%s' % (what, x, y, pc(A, x, y, 0.5), pc(A, x, y, 2.0), x+50, y, pc(B, x+50, y, 3.0), pc(B, x+50, y, 4.5)))
                log('   A wall r=2.0 z1.0: %s ; B wall r=2.0 z3.5: %s' % (pc(A, x+2.0, y, 1.0), pc(B, x+52.0, y, 3.5)))
            for x in (10, 30):
                log('CSK A(%d,26): r2.9 z0.2=%s r2.9 z1.3=%s r1.9 z1.0=%s r1.9 z1.45=%s' % (x, pc(A, x+2.9, 26, 0.2), pc(A, x+2.9, 26, 1.3), pc(A, x+1.9, 26, 1.0), pc(A, x+1.9, 26, 1.45)))
            for i, d in enumerate([3.0, 3.1, 3.2, 3.3, 3.4, 3.5]):
                x = 4 + 6.4 * i
                log('TEST %.1f at (%.1f,5): centre=%s r(d/2-0.03)=%s r(d/2+0.03)=%s' % (d, x, pc(A, x, 5, 2.5), pc(A, x + d/2 - 0.03, 5, 2.5), pc(A, x + d/2 + 0.03, 5, 2.5)))
            for i, d in enumerate([5.4, 5.6, 5.8]):
                x = 58 + 12 * i
                log('INSERT %.1f at (%d,54): centre z2.5=%s r(d/2-0.03)=%s r(d/2+0.03)=%s' % (d, x, pc(B, x, 54, 2.5), pc(B, x + d/2 - 0.03, 54, 2.5), pc(B, x + d/2 + 0.03, 54, 2.5)))
            if C:
                cx = 100 + 5 + 32.7 / 2
                cy = 5 + 26.5 / 2
                log('POCKET C centre z4.0=%s z3.1=%s z2.9=%s ; inner edge x=%.2f: %s / x=%.2f: %s' % (pc(C, cx, cy, 4.0), pc(C, cx, cy, 3.1), pc(C, cx, cy, 2.9), 105.05, pc(C, 105.05, cy, 4), 104.95, pc(C, 104.95, cy, 4)))
            open(os.path.join(HERE, 'result.txt'), 'w', encoding='utf8').write('\n'.join(out))
            return
        if mode == 'adapter':
            des = adsk.fusion.Design.cast(app.activeDocument.products.itemByProductType('DesignProductType'))
            r = des.rootComponent
            log('doc ' + app.activeDocument.name)
            for o in r.allOccurrences:
                n = o.component.name
                if n == 'Untitled' or n.startswith('N20'):
                    ob = o.boundingBox
                    log('== %s [%s] world x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % (n, o.fullPathName, ob.minPoint.x*10, ob.maxPoint.x*10, ob.minPoint.y*10, ob.maxPoint.y*10, ob.minPoint.z*10, ob.maxPoint.z*10))
                    if n != 'Untitled':
                        # N20: list planar faces normal to X with large area (gearbox faces)
                        for b in o.bRepBodies:
                            for f in b.faces:
                                g = f.geometry
                                if isinstance(g, adsk.core.Plane) and abs(g.normal.x) > 0.99 and f.area * 100 > 40:
                                    log('   N20 plane x=%.2f n.x=%.0f area=%.1f body=%s' % (f.pointOnFace.x*10, g.normal.x, f.area*100, b.name))
                        continue
                    for b in o.bRepBodies:
                        for f in b.faces:
                            g = f.geometry
                            fb = f.boundingBox
                            if isinstance(g, adsk.core.Cylinder):
                                log('   CYL d=%.2f axis=(%.2f,%.2f,%.2f) x %.2f..%.2f area=%.1f' % (g.radius*20, g.axis.x, g.axis.y, g.axis.z, fb.minPoint.x*10, fb.maxPoint.x*10, f.area*100))
                            elif isinstance(g, adsk.core.Plane):
                                log('   PLANE n=(%.2f,%.2f,%.2f) x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f area=%.1f' % (g.normal.x, g.normal.y, g.normal.z, fb.minPoint.x*10, fb.maxPoint.x*10, fb.minPoint.y*10, fb.maxPoint.y*10, fb.minPoint.z*10, fb.maxPoint.z*10, f.area*100))
                            else:
                                log('   %s x %.2f..%.2f area=%.1f' % (type(g).__name__, fb.minPoint.x*10, fb.maxPoint.x*10, f.area*100))
            open(os.path.join(HERE, 'result.txt'), 'w', encoding='utf8').write('\n'.join(out))
            return
        if mode == 'brush2':
            des = adsk.fusion.Design.cast(app.activeDocument.products.itemByProductType('DesignProductType'))
            r = des.rootComponent
            log('doc ' + app.activeDocument.name)
            def mm3(p):
                return '(%.2f,%.2f,%.2f)' % (p.x * 10, p.y * 10, p.z * 10)
            br = None
            for o in r.allOccurrences:
                if o.component.name == 'แปรง':
                    br = o
            # square stub faces (local coords, x 160..165)
            b = br.component.bRepBodies.item(0)
            for f in b.faces:
                fb = f.boundingBox
                if fb.minPoint.x * 10 > 159.9 and fb.maxPoint.x * 10 <= 165.01:
                    g = f.geometry
                    t = type(g).__name__
                    extra = ''
                    if isinstance(g, adsk.core.Plane):
                        extra = 'n=(%.2f,%.2f,%.2f)' % (g.normal.x, g.normal.y, g.normal.z)
                    log('STUB face %s %s bbox %s-%s area=%.2f' % (t, extra, mm3(fb.minPoint), mm3(fb.maxPoint), f.area * 100))
            for f in b.faces:
                fb = f.boundingBox
                if fb.maxPoint.x * 10 <= 10.01:
                    g = f.geometry
                    log('OTHER-END face %s bbox %s-%s area=%.2f' % (type(g).__name__, mm3(fb.minPoint), mm3(fb.maxPoint), f.area * 100))
            # brush ends in world
            T = br.transform2
            for lx in (5.0, 165.0):
                p = adsk.core.Point3D.create(lx / 10, 0, 0); p.transformBy(T)
                log('brush end local x=%.0f -> world %s' % (lx, mm3(p)))
            ends = []
            for lx in (5.0, 165.0):
                p = adsk.core.Point3D.create(lx / 10, 0, 0); p.transformBy(T); ends.append(p)
            # occurrences whose bbox is within 25 mm of a brush end
            for o in r.allOccurrences:
                if o.component.name == 'แปรง' or o.childOccurrences.count > 0:
                    continue
                ob = o.boundingBox
                for i, e in enumerate(ends):
                    dx = max(ob.minPoint.x - e.x, 0, e.x - ob.maxPoint.x)
                    dy = max(ob.minPoint.y - e.y, 0, e.y - ob.maxPoint.y)
                    dz = max(ob.minPoint.z - e.z, 0, e.z - ob.maxPoint.z)
                    d = (dx*dx + dy*dy + dz*dz) ** 0.5 * 10
                    if d < 25:
                        cyl = set()
                        for bb_ in o.bRepBodies:
                            for f in bb_.faces:
                                g = f.geometry
                                if isinstance(g, adsk.core.Cylinder):
                                    cyl.add(round(g.radius * 20, 2))
                        log('NEAR end%d d=%.1f: %s [%s] bbox %s-%s cyl Ø %s' % (i, d, o.fullPathName, o.component.name, mm3(ob.minPoint), mm3(ob.maxPoint), sorted(cyl)[:12]))
            open(os.path.join(HERE, 'result.txt'), 'w', encoding='utf8').write('\n'.join(out))
            return
        if mode == 'brush':
            des = adsk.fusion.Design.cast(app.activeDocument.products.itemByProductType('DesignProductType'))
            log('doc ' + app.activeDocument.name)
            r = des.rootComponent
            want = ('แปรง', 'sluck', 'n20', 'filament', 'spira', 'brush', 'scoop', 'guard', 'coupl', 'bearing', 'shaft')
            seen = set()
            def mm3(p):
                return '(%.2f,%.2f,%.2f)' % (p.x * 10, p.y * 10, p.z * 10)
            for o in r.allOccurrences:
                n = o.component.name
                if not any(w in n.lower() for w in want) or n in seen:
                    continue
                seen.add(n)
                c = o.component
                ob = o.boundingBox
                log('== %s  [occ %s] world bbox %s-%s size=(%.2f,%.2f,%.2f)' % (n, o.fullPathName, mm3(ob.minPoint), mm3(ob.maxPoint),
                    (ob.maxPoint.x-ob.minPoint.x)*10, (ob.maxPoint.y-ob.minPoint.y)*10, (ob.maxPoint.z-ob.minPoint.z)*10))
                bl = list(c.bRepBodies)
                log('   bodies=%d subOcc=%d' % (len(bl), c.allOccurrences.count))
                for b in bl[:6]:
                    bb = b.boundingBox
                    log('   body %s local bbox %s-%s size=(%.2f,%.2f,%.2f) vol=%.0f' % (b.name, mm3(bb.minPoint), mm3(bb.maxPoint),
                        (bb.maxPoint.x-bb.minPoint.x)*10, (bb.maxPoint.y-bb.minPoint.y)*10, (bb.maxPoint.z-bb.minPoint.z)*10, b.volume*1000))
                    cyl = {}
                    planes = []
                    for f in b.faces:
                        g = f.geometry
                        if isinstance(g, adsk.core.Cylinder):
                            k = (round(g.radius*20, 2), round(g.axis.x, 2), round(g.axis.y, 2), round(g.axis.z, 2))
                            cyl.setdefault(k, []).append(mm3(g.origin))
                        elif isinstance(g, adsk.core.Plane) and f.area * 100 > 30:
                            planes.append('n=(%.2f,%.2f,%.2f)@%s a=%.0f' % (g.normal.x, g.normal.y, g.normal.z, mm3(f.pointOnFace), f.area*100))
                    for k in sorted(cyl):
                        log('      CYL d=%.2f axis=(%.2f,%.2f,%.2f) n=%d e.g. %s' % (k[0], k[1], k[2], k[3], len(cyl[k]), cyl[k][0]))
                    for pl in planes[:10]:
                        log('      PLANE ' + pl)
            open(os.path.join(HERE, 'result.txt'), 'w', encoding='utf8').write('\n'.join(out))
            return
        if mode == 'esp32':
            des = adsk.fusion.Design.cast(app.activeDocument.products.itemByProductType('DesignProductType'))
            log('doc ' + app.activeDocument.name)
            r = des.rootComponent
            names = sorted(set(o.component.name for o in r.allOccurrences))
            log('components: ' + ' | '.join(names))
            def mmp(p):
                return '(%.2f,%.2f,%.2f)' % (p.x * 10, p.y * 10, p.z * 10)
            for o in r.allOccurrences:
                n = o.component.name
                if 'ESP' in n.upper() or 'EXPANSION' in n.upper():
                    log('== %s' % o.fullPathName)
                    c = o.component
                    bl = list(c.bRepBodies)
                    for so in c.allOccurrences:
                        bl += list(so.bRepBodies)
                    for b in bl:
                        bb = b.boundingBox
                        log('  body %s bbox %s-%s size=(%.2f,%.2f,%.2f)' % (b.name, mmp(bb.minPoint), mmp(bb.maxPoint),
                            (bb.maxPoint.x-bb.minPoint.x)*10, (bb.maxPoint.y-bb.minPoint.y)*10, (bb.maxPoint.z-bb.minPoint.z)*10))
                        holes = {}
                        for f in b.faces:
                            g = f.geometry
                            if isinstance(g, adsk.core.Cylinder) and g.radius * 10 > 1.0 and g.radius * 10 < 2.5:
                                key = (round(g.origin.x*10, 2), round(g.origin.y*10, 2), round(g.origin.z*10, 2))
                                holes[key] = (g.radius * 20, g.axis)
                        for k, (d, ax) in sorted(holes.items()):
                            log('    HOLE d=%.2f at (%.2f,%.2f,%.2f) axis=(%.2f,%.2f,%.2f)' % (d, k[0], k[1], k[2], ax.x, ax.y, ax.z))
                        if b.name != 'Body1':
                            continue
                    break
            open(os.path.join(HERE, 'result.txt'), 'w', encoding='utf8').write('\n'.join(out))
            return
        if mode == 'cy15':
            cy15(app, log)
            open(os.path.join(HERE, 'result.txt'), 'w', encoding='utf8').write('\n'.join(out))
            return
        log('design: %s type=%s' % (app.activeDocument.name, design.designType))

        def bodies(occ):
            res = [b for b in occ.bRepBodies]
            for c in occ.childOccurrences:
                res += bodies(c)
            return res

        def bb(o):
            b = o.boundingBox
            return '(%.1f,%.1f,%.1f)-(%.1f,%.1f,%.1f)' % tuple(v * 10 for v in (
                b.minPoint.x, b.minPoint.y, b.minPoint.z, b.maxPoint.x, b.maxPoint.y, b.maxPoint.z))

        for o in root.occurrences:
            log('OCC %s grounded=%s bbox_mm=%s' % (o.name, o.isGrounded, bb(o)))

        for coll, kind in ((root.joints, 'JOINT'), (root.asBuiltJoints, 'ASBUILT')):
            for j in coll:
                try:
                    o1 = j.occurrenceOne.name if j.occurrenceOne else None
                    o2 = j.occurrenceTwo.name if j.occurrenceTwo else None
                except Exception:
                    o1 = o2 = '?'
                jm = j.jointMotion
                extra = ''
                try:
                    if jm.jointType == adsk.fusion.JointTypes.RevoluteJointType:
                        ax = jm.rotationAxisVector
                        extra = ' rotAxis=(%.3f,%.3f,%.3f) rot=%.1fdeg' % (ax.x, ax.y, ax.z, math.degrees(jm.rotationValue))
                except Exception:
                    pass
                log('%s %s type=%s suppressed=%s one=%s two=%s%s' % (kind, j.name, jm.jointType, j.isSuppressed, o1, o2, extra))
        log('rigidGroups count=%d' % root.rigidGroups.count)
        for r in root.rigidGroups:
            log('RIGID %s suppressed=%s: %s' % (r.name, r.isSuppressed, [o.name for o in r.occurrences]))
        log('root attrs: ' + ', '.join(a for a in dir(root) if 'onstraint' in a or 'igid' in a or 'elation' in a))
        for a in dir(root):
            if 'onstraint' in a:
                try:
                    coll = getattr(root, a)
                    log('%s count=%s' % (a, coll.count))
                    for i in range(coll.count):
                        c = coll.item(i)
                        info_ = [c.name] if hasattr(c, 'name') else [str(c)]
                        for k in ('objectType', 'isSuppressed', 'entityOne', 'entityTwo', 'occurrenceOne', 'occurrenceTwo'):
                            try:
                                v = getattr(c, k)
                                if hasattr(v, 'name'):
                                    v = v.name
                                elif hasattr(v, 'objectType'):
                                    v = v.objectType
                                info_.append('%s=%s' % (k, v))
                            except Exception:
                                pass
                        log('  ' + ' '.join(str(x) for x in info_))
                        for k in dir(c):
                            if k.startswith('_') or k in ('this', 'thisown', 'cast', 'classType'):
                                continue
                            try:
                                v = getattr(c, k)
                                if callable(v):
                                    continue
                                d = v
                                if hasattr(v, 'name'):
                                    d = 'name:' + v.name
                                elif hasattr(v, 'objectType'):
                                    d = v.objectType
                                    try:
                                        d += ' assy=' + v.assemblyContext.name
                                    except Exception:
                                        pass
                                    try:
                                        d += ' body=' + v.body.name
                                    except Exception:
                                        pass
                                log('     .%s = %s' % (k, d))
                            except Exception as e:
                                log('     .%s ! %s' % (k, e))
                except Exception as e:
                    log('%s err %s' % (a, e))

        wheels = [o for o in root.occurrences if '65mm' in o.name]
        for o in root.occurrences:
            if 'Motor_25GA' in o.name:
                ms = bodies(o)
                cyl = None
                for b in ms:
                    for f in b.faces:
                        g = f.geometry
                        if isinstance(g, adsk.core.Cylinder) and (cyl is None or g.radius < cyl.radius) and f.area > 0:
                            cyl = cyl
                log('MOTOR %s bbox=%s' % (o.name, bb(o)))
        brk = {('L' if 'Bracket_L' in o.name else 'R'): o for o in root.occurrences if 'Motor_Bracket' in o.name}

        def analyse(o):
            bs = bodies(o)
            best = None
            for b in bs:
                for f in b.faces:
                    g = f.geometry
                    if isinstance(g, adsk.core.Cylinder):
                        if best is None or f.area > best[0].area:
                            best = (f, g)
            if best is None:
                return None
            f, g = best
            a = g.axis.copy(); a.normalize()
            p0 = g.origin
            tmin, tmax, rmax = 1e9, -1e9, 0
            for b in bs:
                for v in b.vertices:
                    d = p0.vectorTo(v.geometry)
                    t = d.dotProduct(a)
                    tmin, tmax = min(tmin, t), max(tmax, t)
                    perp = d.copy(); s = a.copy(); s.scaleBy(t); perp.subtract(s)
                    rmax = max(rmax, perp.length)
            c = p0.copy(); s = a.copy(); s.scaleBy((tmin + tmax) / 2); c.translateBy(s)
            return dict(face=f, axis=a, center=c, width=(tmax - tmin) * 10, r=rmax * 10, cylr=g.radius * 10)

        info = []
        for o in wheels:
            w = analyse(o)
            if w is None:
                log('WHEEL %s: no cylinder found' % o.name)
                continue
            c = w['center']
            log('WHEEL %s axis=(%.3f,%.3f,%.3f) centre_mm=(%.2f,%.2f,%.2f) width=%.2f r_max=%.2f biggest_cyl_r=%.2f bottom_z=%.2f'
                % (o.name, w['axis'].x, w['axis'].y, w['axis'].z, c.x * 10, c.y * 10, c.z * 10, w['width'], w['r'], w['cylr'], c.z * 10 - w['r']))
            info.append((o, w))

        info.sort(key=lambda t: t[1]['center'].x)   # left first
        for (o, w), side in zip(info, 'LR'):
            cx = w['center'].x * 10
            inner = cx + w['width'] / 2 if side == 'L' else cx - w['width'] / 2
            log('  side %s: inner face x=%.2f (expect %.1f) ; dy=%.2f dz=%.2f' % (
                side, inner, IN_L if side == 'L' else IN_R, w['center'].y * 10 - AX_Y, w['center'].z * 10 - AX_Z))
            if side in brk:
                upr = 33.0 if side == 'L' else 217.0
                log('  gap wheel inner face -> bracket upright: %.2f mm' % abs(upr - inner))

        if mode == 'fix':
            for (o, w), side in zip(info, 'LR'):
                a = w['axis']
                tgt_dir = adsk.core.Vector3D.create(1 if a.x >= 0 else -1, 0, 0)
                R = adsk.core.Matrix3D.create()
                R.setToRotateTo(a, tgt_dir)
                M = o.transform2.copy()
                M.transformBy(R)
                c = w['center'].copy(); c.transformBy(R)
                tx = (IN_L - w['width'] / 2) if side == 'L' else (IN_R + w['width'] / 2)
                T = adsk.core.Matrix3D.create()
                T.translation = adsk.core.Vector3D.create(tx / 10 - c.x, AX_Y / 10 - c.y, AX_Z / 10 - c.z)
                M.transformBy(T)
                o.transform2 = M
                log('moved %s' % o.name)
            try:
                if design.designType == adsk.fusion.DesignTypes.ParametricDesignType:
                    design.snapshots.add()
                    log('position captured')
            except Exception:
                log('snapshot: ' + traceback.format_exc())

        if mode == 'joints':
            for c in root.assemblyConstraints:
                c.isSuppressed = True
                log('suppressed ' + c.name)
            motors = sorted([o for o in root.occurrences if 'Motor_25GA' in o.name], key=lambda o: o.boundingBox.minPoint.x)
            for o in root.occurrences:
                if '65mm' not in o.name and not o.isGrounded:
                    o.isGrounded = True
                    log('grounded ' + o.name)
            for (o, w), side, m in zip(info, 'LR', motors):
                geo = adsk.fusion.JointGeometry.createByNonPlanarFace(w['face'], adsk.fusion.JointKeyPointTypes.MiddleKeyPoint)
                ji = root.asBuiltJoints.createInput(o, m, geo)
                ji.setAsRevoluteJointMotion(adsk.fusion.JointDirections.ZAxisJointDirection)
                j = root.asBuiltJoints.add(ji)
                j.name = 'Wheel_%s_revolute' % side
                log('joint ' + j.name)

        if mode == 'standoff':
            POSTS = [(32, 60), (218, 60), (45, 150), (205, 150), (45, 235), (205, 235)]
            so = [o for o in root.occurrences if o.name.startswith('Standoffs')]
            for o in so:
                for b in bodies(o):
                    bx = b.boundingBox
                    log('STANDOFF body %s z=%.2f..%.2f x=%.1f..%.1f y=%.1f..%.1f' % (b.name, bx.minPoint.z * 10, bx.maxPoint.z * 10,
                        bx.minPoint.x * 10, bx.maxPoint.x * 10, -bx.maxPoint.y * 10, -bx.minPoint.y * 10))
            plates = {}
            for o in root.occurrences:
                for b in bodies(o):
                    if b.name in ('Floor_A', 'Floor_B', 'Deck_Front', 'Deck_Rear'):
                        plates[b.name] = b
            for name, b in sorted(plates.items()):
                bx = b.boundingBox
                zt, zb = bx.maxPoint.z * 10, bx.minPoint.z * 10
                for (x, y) in POSTS:
                    X, Y = x / 10.0, -y / 10.0
                    if not (bx.minPoint.x < X < bx.maxPoint.x and bx.minPoint.y < Y < bx.maxPoint.y):
                        continue
                    res = []
                    for z in (zb + 0.1, (zb + zt) / 2, zt - 0.1):
                        c = b.pointContainment(adsk.core.Point3D.create(X, Y, z / 10.0))
                        res.append({0: 'IN', 1: 'ON', 2: 'OUT'}.get(c, c))
                    side = b.pointContainment(adsk.core.Point3D.create(X + 0.25, Y, (zb + zt) / 20.0))
                    log('HOLE %s post(%d,%d) plate z %.1f..%.1f centre=%s ; 2.5mm off-centre=%s' % (name, x, y, zb, zt, res, {0: 'IN', 1: 'ON', 2: 'OUT'}.get(side, side)))

        if mode == 'holes':
            pl = {}
            for o in root.occurrences:
                for b in bodies(o):
                    if b.name in ('Floor_A', 'Floor_B', 'Deck_Front', 'Deck_Rear'):
                        pl[b.name] = b
            NM = {0: 'IN', 1: 'ON', 2: 'OUT'}
            log('bolt_d param = %s' % design.userParameters.itemByName('bolt_d').expression)
            for n, b in sorted(pl.items()):
                cnt = {}
                for f in b.faces:
                    g = f.geometry
                    if isinstance(g, adsk.core.Cylinder) and abs(g.axis.z) > 0.99:
                        d = round(g.radius * 20, 2)
                        cnt.setdefault(d, []).append('(%.1f,%.1f)' % (g.origin.x * 10, -g.origin.y * 10))
                for d in sorted(cnt):
                    log('CYL %s d=%.2f n=%d %s' % (n, d, len(cnt[d]), ' '.join(cnt[d][:8])))
            for (name, x, y, z, what) in (('Floor_A', 50, 190, 2.0, 'seam bolt A/B (Floor_A lap)'), ('Floor_B', 50, 190, 4.0, 'seam bolt A/B (Floor_B lap)'),
                                          ('Floor_A', 40.7, 102, 3.5, 'bracket hole L'), ('Floor_A', 32, 60, 3.5, 'standoff hole'), ('Deck_Front', 32, 60, 47, 'standoff hole deck')):
                b = pl[name]
                res = []
                for r in (1.55, 1.58, 1.62, 1.65, 1.72):
                    res.append('r%.2f=%s' % (r, NM.get(b.pointContainment(adsk.core.Point3D.create((x + r) / 10.0, -y / 10.0, z / 10.0)))))
                log('HOLE %s %s (%.1f,%.1f,z%.1f): %s' % (what, name, x, y, z, ' '.join(res)))

        if mode == 'v2check':
            NM = {0: 'IN', 1: 'ON', 2: 'OUT'}
            log('occs: ' + ' | '.join(o.name for o in root.occurrences))
            B = {}
            for o in root.occurrences:
                for b in bodies(o):
                    B[(o.name, b.name)] = b
            fa_occ = [o for o in root.occurrences if o.name.startswith('Floor_A')][0]
            log('Floor_A body count = %d (%s)' % (fa_occ.component.bRepBodies.count, [b.name for b in fa_occ.component.bRepBodies]))
            def get(prefix, bname=None):
                for (on, bn), b in B.items():
                    if on.startswith(prefix) and (bname is None or bn == bname):
                        return b
            fa = get('Floor_A', 'Floor_A'); hh = get('Brush_Head_Holder v2'); br = get('Brush D40x150 + N20 (dummy) v2', 'brush')
            P = lambda b, x, y, z: NM.get(b.pointContainment(adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)))
            # socket: centre y30 z10, expect half 6.45 ; depth from x48 back to 37.5
            log('SOCKET y: 23.60=%s 23.50=%s | 36.40=%s 36.50=%s (x 43, z10)' % (P(hh, 43, 23.60, 10), P(hh, 43, 23.50, 10), P(hh, 43, 36.40, 10), P(hh, 43, 36.50, 10)))
            log('SOCKET z: 3.60=%s 3.50=%s | 16.40=%s 16.50=%s (x 43, y30)' % (P(hh, 43, 30, 3.60), P(hh, 43, 30, 3.50), P(hh, 43, 30, 16.40), P(hh, 43, 30, 16.50)))
            log('SOCKET depth: x37.6=%s x37.4 (y26,z6, outside relief)=%s | relief x36.6 y30 z10=%s' % (P(hh, 37.6, 26, 6), P(hh, 37.4, 26, 6), P(hh, 36.6, 30, 10)))
            mm_ = app.measureManager
            log('GAP HeadHolder<->brush = %.3f mm' % (mm_.measureMinimumDistance(hh, br).value * 10))
            for (x, y) in ((41, 65), (209, 65)):
                log('TRAYHOLE (%d,%d): centre z2.5=%s r1.95=%s r2.05=%s' % (x, y, P(fa, x, y, 2.5), P(fa, x + 1.95, y, 2.5), P(fa, x + 2.05, y, 2.5)))
            for (on, bn), b in sorted(B.items()):
                if on.startswith(('Brush', 'Debris', 'Tray')):
                    x = b.boundingBox
                    log('PART %s / %s x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (on, bn, x.minPoint.x*10, x.maxPoint.x*10, -x.maxPoint.y*10, -x.minPoint.y*10, x.minPoint.z*10, x.maxPoint.z*10))

        if mode == 'holders':
            NM = {0: 'IN', 1: 'ON', 2: 'OUT'}
            B = {}
            for o in root.occurrences:
                for b in bodies(o):
                    B[(o.name, b.name)] = b
            def get(prefix, bname=None):
                for (on, bn), b in B.items():
                    if on.startswith(prefix) and (bname is None or bn == bname):
                        return b
            fa = get('Floor_A', 'Floor_A'); hh = get('Brush_Head_Holder'); mh = get('Brush_Motor_Holder')
            head = get('Brush D40', 'bearing head 25x25x10'); n20 = get('Brush D40', 'N20 body'); br = get('Brush D40', 'brush')
            P = lambda b, x, y, z: NM.get(b.pointContainment(adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)))
            log('NOTCH centre (41,30) z2.5=%s | x35.4=%s x35.8=%s | y13.9=%s y14.3=%s | y45.7=%s y46.1=%s' % (
                P(fa, 41, 30, 2.5), P(fa, 35.4, 30, 2.5), P(fa, 35.8, 30, 2.5), P(fa, 41, 13.9, 2.5), P(fa, 41, 14.3, 2.5), P(fa, 41, 45.7, 2.5), P(fa, 41, 46.1, 2.5)))
            # remaining rail width at notch: floor from x 25 to 35.6
            log('RAIL left of notch: x25.2=%s x35.4=%s (width = 35.6-25 = 10.6)' % (P(fa, 25.2, 30, 2.5), P(fa, 35.4, 30, 2.5)))
            for (x, y) in ((31, 22), (31, 38), (216, 17.5), (216, 42.5)):
                log('BOLT (%.1f,%.1f): centre z3.5=%s r1.55=%s r1.65=%s | csk r2.9 z0.2=%s r2.9 z1.3=%s' % (
                    x, y, P(fa, x, y, 3.5), P(fa, x + 1.55, y, 3.5), P(fa, x + 1.65, y, 3.5), P(fa, x + 2.9, y, 0.2), P(fa, x + 2.9, y, 1.3)))
            for nm, b in (('HeadHolder', hh), ('MotorHolder', mh), ('head', head), ('N20', n20)):
                x = b.boundingBox
                log('BBOX %s x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % (nm, x.minPoint.x*10, x.maxPoint.x*10, -x.maxPoint.y*10, -x.minPoint.y*10, x.minPoint.z*10, x.maxPoint.z*10))
            mm_ = app.measureManager
            d = lambda a, b: mm_.measureMinimumDistance(a, b).value * 10
            log('GAP head<->HeadHolder = %.3f ; N20<->MotorHolder = %.3f' % (d(head, hh), d(n20, mh)))
            # slot open top check: point above head inside holder footprint
            log('HeadHolder slot: (44,30,z23)=%s (44,30,z10)=%s ; wall (36.5,30,z10)=%s' % (P(hh, 44, 30, 23), P(hh, 44, 30, 10), P(hh, 36.5, 30, 10)))
            log('MotorHolder tunnel: (220,30,z10)=%s wall (220,22.3,z10)=%s roof (220,30,z16.5)=%s' % (P(mh, 220, 30, 10), P(mh, 220, 22.3, 10), P(mh, 220, 30, 16.5)))
            for nm, b in (('HeadHolder', hh), ('MotorHolder', mh)):
                for (on, bn), ob in B.items():
                    if on.startswith(('65mm', 'Standoffs', 'Deck_Front', 'Upper deck', 'Brush D40', 'Floor_A')):
                        try:
                            log('HDIST %s -> %s/%s = %.2f' % (nm, on, bn, d(b, ob)))
                        except Exception as e:
                            log('HDIST %s -> %s err %s' % (nm, on, e))

        if mode == 'dummyread':
            log('activeComponent: %s' % design.activeComponent.name)
            for o in root.occurrences:
                if o.component.name.startswith('Brush'):
                    log('COMP %s bodies=%s' % (o.component.name, [b.name for b in o.component.bRepBodies]))
            log('occs: ' + ', '.join(o.name for o in root.occurrences))

        if mode == 'dummystate':
            log('activeEditObject: %s' % (design.activeEditObject.objectType if design.activeEditObject else None))
            try:
                log('activeEditObject name: %s' % design.activeEditObject.name)
            except Exception:
                pass
            for o in root.occurrences:
                if o.component.name.startswith(('Brush', 'Brush_')):
                    c = o.component
                    log('COMP %s bodies=%s' % (c.name, [b.name for b in c.bRepBodies]))
                    for i in range(c.features.baseFeatures.count):
                        bf = c.features.baseFeatures.item(i)
                        log('   baseFeature %s isSuppressed=%s' % (bf.name, bf.isSuppressed))
            if mode == 'dummystate' and design.activeEditObject and design.activeEditObject.objectType == 'adsk::fusion::BaseFeature':
                design.activeEditObject.finishEdit()
                log('finished open base feature edit')
            log('activeComponent before: %s' % design.activeComponent.name)
            design.activateRootComponent()
            log('activeComponent after: %s' % design.activeComponent.name)
            for o in root.occurrences:
                if o.component.name.startswith('Brush D40x150'):
                    c = o.component
                    old = c.bRepBodies.itemByName('square cap 10x10')
                    if old:
                        c.features.removeFeatures.add(old)
                        log('removed square cap 10x10')
                    if not c.bRepBodies.itemByName('bearing head 25x25x10'):
                        tb = adsk.fusion.TemporaryBRepManager.get()
                        obb = adsk.core.OrientedBoundingBox3D.create(adsk.core.Point3D.create(4.4, -3.0, 1.0),
                            adsk.core.Vector3D.create(1, 0, 0), adsk.core.Vector3D.create(0, 1, 0), 1.0, 2.5, 2.5)
                        bf2 = c.features.baseFeatures.add()
                        bf2.startEdit()
                        try:
                            nb = c.bRepBodies.add(tb.createBox(obb), bf2)
                            nb.name = 'bearing head 25x25x10'
                        finally:
                            bf2.finishEdit()
                        log('added bearing head 25x25x10')
                    log('COMP after %s bodies=%s' % (c.name, [b.name for b in c.bRepBodies]))
                    for b in c.bRepBodies:
                        x = b.boundingBox
                        log('   %s x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (b.name, x.minPoint.x*10, x.maxPoint.x*10, -x.maxPoint.y*10, -x.minPoint.y*10, x.minPoint.z*10, x.maxPoint.z*10))
            bad = []
            for i in range(design.timeline.count):
                it = design.timeline.item(i)
                try:
                    if it.healthState not in (adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState, 4):
                        bad.append('%d %s %s' % (i, it.name, it.healthState))
                except Exception:
                    pass
            log('timeline count=%d bad=%s' % (design.timeline.count, bad))

        if mode == 'brushwin':
            NM = {0: 'IN', 1: 'ON', 2: 'OUT'}
            fa = None
            bru = {}
            others = {}
            for o in root.occurrences:
                for b in bodies(o):
                    if b.name == 'Floor_A':
                        fa = b
                    if o.name.startswith('Brush D40'):
                        bru[b.name] = b
                    else:
                        others.setdefault(o.name, []).append(b)
            pc = lambda x, y, z: NM.get(fa.pointContainment(adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)))
            log('WIN centre (125,50,z2.5)=%s (60,20)=%s (190,85)=%s' % (pc(125, 50, 2.5), pc(60, 20, 2.5), pc(190, 85, 2.5)))
            log('WIN edges: x46.8=%s x47.2=%s | x202.8=%s x203.2=%s | y8.3=%s y8.7=%s | y91.8=%s y92.2=%s (z2.5, other coord mid)' % (
                pc(46.8, 50, 2.5), pc(47.2, 50, 2.5), pc(202.8, 50, 2.5), pc(203.2, 50, 2.5), pc(125, 8.3, 2.5), pc(125, 8.7, 2.5), pc(125, 91.8, 2.5), pc(125, 92.2, 2.5)))
            for (x, y) in ((32, 60), (218, 60)):
                log('STANDOFF hole (%d,%d) centre z3.5=%s r1.65=%s' % (x, y, pc(x, y, 3.5), pc(x + 1.65, y, 3.5)))
            log('BRACKET L pocket (49,110,z4)=%s floor under pocket (49,110,z2)=%s ; bracket hole (40.7,102,z2.5)=%s ; R pocket (201,110,z4)=%s' % (
                pc(49, 110, 4), pc(49, 110, 2), pc(40.7, 102, 2.5), pc(201, 110, 4)))
            log('RIBS front (125,1.5) z14.8=%s z15.2=%s | left (45.5,60) z14.8=%s z15.2=%s | right (204.5,60) z14.8=%s z15.2=%s' % (
                pc(125, 1.5, 14.8), pc(125, 1.5, 15.2), pc(45.5, 60, 14.8), pc(45.5, 60, 15.2), pc(204.5, 60, 14.8), pc(204.5, 60, 15.2)))
            mm_ = app.measureManager
            for n, b in bru.items():
                bx = b.boundingBox
                log('BRUSHPART %s x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % (n, bx.minPoint.x*10, bx.maxPoint.x*10, -bx.maxPoint.y*10, -bx.minPoint.y*10, bx.minPoint.z*10, bx.maxPoint.z*10))
            br = bru.get('brush')
            for n, bl in others.items():
                d = min(mm_.measureMinimumDistance(br, x).value * 10 for x in bl)
                dn = min(mm_.measureMinimumDistance(bru['N20 body'], x).value * 10 for x in bl)
                dc = min(mm_.measureMinimumDistance(bru['square cap 10x10'], x).value * 10 for x in bl)
                log('BDIST brush->%s = %.2f ; N20->%s = %.2f ; cap->%s = %.2f' % (n, d, n, dn, n, dc))

        if mode == 'upper':
            NM = {0: 'IN', 1: 'ON', 2: 'OUT'}
            df = None
            dummies = []
            others = {}
            for o in root.occurrences:
                for b in bodies(o):
                    if b.name == 'Deck_Front':
                        df = b
                    if o.name.startswith('Upper deck boards'):
                        dummies.append(b)
                    else:
                        others.setdefault(o.name, []).append(b)
            bx = df.boundingBox
            log('Deck_Front bbox z %.2f..%.2f' % (bx.minPoint.z*10, bx.maxPoint.z*10))
            pc = lambda x, y, z: NM.get(df.pointContainment(adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)))
            BUCKS = [('XL4005', 42.0, 14.0, 43.18, 20.8), ('MINI560_Pi', 42.0, 42.0, 33.0, 18.0), ('MINI560_servo', 42.0, 66.6, 33.0, 18.0), ('Mini360', 42.0, 91.2, 17.0, 11.0)]
            nslot = 0
            for (n, x0, y0, L, W) in BUCKS:
                iw, il = W + 0.4, L + 0.4
                xa, xb, ya, yb = x0, x0 + il, y0, y0 + iw
                xm = (xa + xb) / 2
                railA = pc(xa + 2, ya - 1, 50.5); railB = pc(xa + 2, yb + 1, 50.5); inside = pc(xa + 2, (ya + yb) / 2, 50.5)
                sA = [pc(xm, ya - 1, z) for z in (45.5, 47, 48.5, 51)]
                sB = [pc(xm, yb + 1, z) for z in (45.5, 47, 48.5, 51)]
                nslot += (all(s == 'OUT' for s in sA)) + (all(s == 'OUT' for s in sB))
                log('BUCK %s x %.1f-%.1f y %.1f-%.1f: railA z50.5=%s railB=%s inside=%s | slotA %s slotB %s | in wheel notch? %s' % (
                    n, xa, xb, ya - 2, yb + 2, railA, railB, inside, sA, sB, 'YES' if (xa < 37 and yb + 2 > 73 and ya - 2 < 147) else 'no'))
            log('slots through: %d / 8' % nslot)
            for (x, y) in ((160.50, 25.68), (208.90, 27.39), (165.50, 78.20), (193.46, 78.20)):
                log('ESPHOLE (%.2f,%.2f): centre z47=%s r1.55=%s r1.65=%s' % (x, y, pc(x, y, 47), pc(x + 1.55, y, 47), pc(x + 1.65, y, 47)))
            mm_ = app.measureManager
            for d in dummies:
                b = d.boundingBox
                log('DUMMY %s x %.1f-%.1f y %.1f-%.1f z %.1f-%.1f' % (d.name, b.minPoint.x*10, b.maxPoint.x*10, -b.maxPoint.y*10, -b.minPoint.y*10, b.minPoint.z*10, b.maxPoint.z*10))
            esp = [d for d in dummies if d.boundingBox.minPoint.z * 10 > 55]
            for n in others:
                if n.startswith(('65mm', 'Standoffs', 'RPi5', 'Motor_25')):
                    dmin = min(mm_.measureMinimumDistance(a, x).value * 10 for a in dummies for x in others[n])
                    de = min(mm_.measureMinimumDistance(a, x).value * 10 for a in esp for x in others[n]) if esp else -1
                    log('UDIST all-dummies->%s = %.2f mm ; ESP32 board->%s = %.2f mm' % (n, dmin, n, de))

        if mode == 'mdd':
            NM = {0: 'IN', 1: 'ON', 2: 'OUT'}
            fa = None
            board = []
            others = {}
            for o in root.occurrences:
                for b in bodies(o):
                    if b.name == 'Floor_A':
                        fa = b
                    if 'MDD3A' in o.name:
                        board.append(b)
                    else:
                        others.setdefault(o.name, []).append(b)
            for (x, y) in ((103.41, 138.71), (103.41, 175.29), (146.59, 138.71), (146.59, 175.29)):
                p = lambda dx, z: NM.get(fa.pointContainment(adsk.core.Point3D.create((x + dx) / 10.0, -y / 10.0, z / 10.0)))
                log('MHOLE (%.2f,%.2f): centre z2.5=%s r1.30 z3=%s r1.40 z3=%s | csk r2.4 z0.2=%s r2.4 z1.2=%s r1.5 z1.0=%s' % (
                    x, y, p(0, 2.5), p(1.30, 3), p(1.40, 3), p(2.4, 0.2), p(2.4, 1.2), p(1.5, 1.0)))
            for b in board:
                bx = b.boundingBox
                log('MBOARD %s z %.2f..%.2f x %.2f..%.2f y %.2f..%.2f' % (b.name, bx.minPoint.z*10, bx.maxPoint.z*10, bx.minPoint.x*10, bx.maxPoint.x*10, -bx.maxPoint.y*10, -bx.minPoint.y*10))
            mm_ = app.measureManager
            bb = max(board, key=lambda b: b.volume)
            for n in others:
                d = min(mm_.measureMinimumDistance(bb, x).value * 10 for x in others[n])
                log('MDIST board->%s = %.2f mm' % (n, d))

        if mode == 'pi':
            NM = {0: 'IN', 1: 'ON', 2: 'OUT'}
            dr = None
            board = []
            tyres = []
            others = {}
            for o in root.occurrences:
                for b in bodies(o):
                    if b.name == 'Deck_Rear':
                        dr = b
                    if o.name.startswith('RPi5'):
                        board.append(b)
                    elif '65mm' in o.name:
                        tyres.append((o.name, b))
                    else:
                        others.setdefault(o.name, []).append(b)
            for (x, y) in ((28.5, 153.5), (86.5, 153.5), (28.5, 202.5), (86.5, 202.5)):
                p = lambda dx, z: NM.get(dr.pointContainment(adsk.core.Point3D.create((x + dx) / 10.0, -y / 10.0, z / 10.0)))
                log('PIHOLE (%.1f,%.1f): centre z45.2=%s z48.8=%s r1.30=%s r1.40=%s' % (x, y, p(0, 45.2), p(0, 48.8), p(1.30, 47), p(1.40, 47)))
            for b in board:
                bx = b.boundingBox
                log('BOARD body %s z %.2f..%.2f x %.1f..%.1f y %.1f..%.1f' % (b.name, bx.minPoint.z*10, bx.maxPoint.z*10, bx.minPoint.x*10, bx.maxPoint.x*10, -bx.maxPoint.y*10, -bx.minPoint.y*10))
            mm_ = app.measureManager
            bb = max(board, key=lambda b: b.volume)
            best = None
            for n, tb in tyres:
                r = mm_.measureMinimumDistance(bb, tb)
                log('DIST board->%s/%s = %.2f mm' % (n, tb.name, r.value * 10))
                best = r.value * 10 if best is None else min(best, r.value * 10)
            log('DIST board->nearest wheel body = %.2f mm' % best)
            for n in others:
                if n.startswith(('Standoffs', 'Motor_25', 'LiPo', 'Deck_Rear')):
                    d = min(mm_.measureMinimumDistance(bb, x).value * 10 for x in others[n])
                    log('DIST board->%s = %.2f mm' % (n, d))

        if mode == 'nuts':
            fb = None
            for o in root.occurrences:
                for b in bodies(o):
                    if b.name == 'Floor_B':
                        fb = b
            NM = {0: 'IN', 1: 'ON', 2: 'OUT'}
            pc = lambda x, y, z: NM.get(fb.pointContainment(adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)))
            for cx in (105.0, 145.0):
                s = -1 if cx < 125 else 1   # toward cup is +x for 105, -x for 145
                t = 1 if cx < 125 else -1
                log('NUT x=%.0f: bolt r2.05 z8=%s r2.15 z8=%s r2.05 z10.9=%s | hex flat(y) 3.55 z3=%s 3.65 z3=%s | hex corner(x) 4.10 z3=%s 4.20 z3=%s | trap top r3 z5.4=%s z5.6=%s | wall to cup x=%.2f z3=%s x=%.2f z3=%s' % (
                    cx, pc(cx + 2.05, 230, 8), pc(cx + 2.15, 230, 8), pc(cx + 2.05, 230, 10.9),
                    pc(cx, 230 + 3.55, 3), pc(cx, 230 + 3.65, 3),
                    pc(cx + t * 4.10, 230, 3), pc(cx + t * 4.20, 230, 3),
                    pc(cx + 3, 230, 5.4), pc(cx + 3, 230, 5.6),
                    cx + t * 4.8, pc(cx + t * 4.8, 230, 3), cx + t * 5.6, pc(cx + t * 5.6, 230, 3)))
            cnt = {}
            for f in fb.faces:
                g = f.geometry
                if isinstance(g, adsk.core.Cylinder) and abs(g.axis.z) > 0.99:
                    cnt.setdefault(round(g.radius * 20, 2), 0)
                    cnt[round(g.radius * 20, 2)] += 1
            log('Floor_B vertical cyl diameters: %s' % cnt)

        if mode == 'masses':
            for o in root.allOccurrences:
                for b in o.bRepBodies:
                    log('MASS %s / %s = %.1f g mat=%s' % (o.fullPathName, b.name, b.physicalProperties.mass * 1000, b.material.name if b.material else '-'))
            log('ROOT mass %.1f g' % (root.physicalProperties.mass * 1000))

        if mode == 'rearview':
            vp = app.activeViewport
            cam = vp.camera
            cam.target = adsk.core.Point3D.create(12.5, -14.0, 1.5)
            cam.eye = adsk.core.Point3D.create(12.5 + 22.0, -14.0 - 38.0, 1.5 + 22.0)
            cam.upVector = adsk.core.Vector3D.create(0, 0, 1)
            cam.isSmoothTransition = False
            vp.camera = cam
            vp.fit()
            log('camera set')

        if mode.startswith('cam '):
            kind = mode.split()[1]
            hide = ('Deck_Front', 'Deck_Rear', 'RPi5', 'Upper deck boards')
            for o in root.occurrences:
                if o.name.startswith(hide):
                    o.isLightBulbOn = kind in ('iso', 'restore')
            if kind != 'restore':
                vp = app.activeViewport
                cam = vp.camera
                cam.cameraType = adsk.core.CameraTypes.PerspectiveCameraType
                P3 = adsk.core.Point3D.create
                views = {
                    'iso': (P3(12.5, -12.5, 2.0), P3(12.5 + 30, -12.5 + 30, 2.0 + 28), None),
                    'head': (P3(4.2, -3.0, 1.0), P3(4.2 - 9, -3.0 + 10, 1.0 + 9), 7.0),
                    'n20': (P3(21.5, -3.0, 1.0), P3(21.5 + 9, -3.0 + 10, 1.0 + 9), 7.0),
                    'below': (P3(12.5, -6.0, 0.0), P3(12.5 + 12, -6.0 + 22, -26.0), None),
                    'side': (P3(12.5, -5.0, 1.0), P3(70.0, -5.0, 1.0), 9.0),
                }
                if kind == 'side':
                    for o in root.occurrences:
                        if o.name.startswith(hide):
                            o.isLightBulbOn = True
                    cam.cameraType = adsk.core.CameraTypes.OrthographicCameraType
                    cam.viewExtents = 6.0
                t, e, ext = views[kind]
                cam.target = t
                cam.eye = e
                cam.upVector = adsk.core.Vector3D.create(0, 0, 1)
                cam.isSmoothTransition = False
                vp.camera = cam
                if ext is None:
                    vp.fit()
                vp.refresh()
            log('cam %s done' % kind)

        if mode in ('shotabove', 'shotbelow', 'restorevis'):
            hide = ('Deck_Front', 'Deck_Rear', 'RPi5', 'Upper deck boards')
            for o in root.occurrences:
                if o.name.startswith(hide):
                    o.isLightBulbOn = (mode == 'restorevis')
                    log('vis %s -> %s' % (o.name, o.isLightBulbOn))
            if mode != 'restorevis':
                vp = app.activeViewport
                cam = vp.camera
                cam.cameraType = adsk.core.CameraTypes.PerspectiveCameraType
                cam.target = adsk.core.Point3D.create(13.5, -5.0, 0.5)
                if mode == 'shotabove':
                    cam.eye = adsk.core.Point3D.create(13.5 + 18.0, -5.0 + 30.0, 0.5 + 28.0)
                else:
                    cam.eye = adsk.core.Point3D.create(13.5 + 14.0, -5.0 + 28.0, 0.5 - 20.0)
                cam.upVector = adsk.core.Vector3D.create(0, 0, 1)
                cam.isSmoothTransition = False
                vp.camera = cam
                vp.fit()
                vp.refresh()
                log('camera set ' + mode)

        if mode == 'cover':
            def bbs(x):
                b = x.boundingBox
                return 'x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (b.minPoint.x * 10, b.maxPoint.x * 10, -b.maxPoint.y * 10, -b.minPoint.y * 10, b.minPoint.z * 10, b.maxPoint.z * 10)
            for o in root.occurrences:
                n = o.name
                if n.startswith(('RPi5', 'Cover', 'Upper deck boards', 'Deck_')):
                    log('OCC %s : %s' % (n, bbs(o)))
                    for b in bodies(o):
                        try:
                            nl = b.lumps.count
                        except Exception:
                            nl = -1
                        log('   body %s solid=%s lumps=%d vol=%.2fcm3 : %s' % (b.name, b.isSolid, nl, b.volume, bbs(b)))
            # pan-tilt opening probe (cover roof z 107.6..110) and Brio window probe
            for o in root.occurrences:
                if o.name.startswith('Cover_'):
                    for b in bodies(o):
                        for (lbl, p) in (('pantilt (125,92,108.8)', (125, 92, 108.8)), ('roof (125,60,108.8)', (125, 60, 108.8)),
                                         ('window (125,11.2,90)', (125, 11.2, 90)), ('wall (75,11.2,90)', (75, 11.2, 90))):
                            r = b.pointContainment(adsk.core.Point3D.create(p[0] / 10.0, -p[1] / 10.0, p[2] / 10.0))
                            log('   probe %s %s -> %s' % (b.name, lbl, r))

        if mode == 'skirt':
            def bbs(x):
                b = x.boundingBox
                return 'x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (b.minPoint.x * 10, b.maxPoint.x * 10, -b.maxPoint.y * 10, -b.minPoint.y * 10, b.minPoint.z * 10, b.maxPoint.z * 10)
            P = lambda x, y, z: adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)
            for o in root.occurrences:
                if o.name.startswith(('Skirt', 'Battery_Door', 'LiPo')):
                    log('OCC %s : %s' % (o.name, bbs(o)))
                    for b in bodies(o):
                        log('   body %s solid=%s lumps=%d vol=%.2fcm3 : %s' % (b.name, b.isSolid, b.lumps.count, b.volume, bbs(b)))
                        if b.name in ('Skirt_FL', 'Skirt_FR'):
                            xs = 40.0 if b.name == 'Skirt_FL' else 210.0
                            for z in (10.0, 14.0, 16.0, 40.0):
                                log('   front probe %s (%.0f,1.2,%.0f) -> %s' % (b.name, xs, z, b.pointContainment(P(xs, 1.2, z))))
            # countersink probes
            for o in root.occurrences:
                for b in bodies(o):
                    if b.name in ('Deck_Front', 'Deck_Rear'):
                        pts = [(28, 25), (222, 49)] if b.name == 'Deck_Front' else [(28, 165), (222, 228)]
                        for (x, y) in pts:
                            for (r, z) in ((2.5, 48.9), (2.0, 48.9), (2.5, 46.0), (1.8, 46.0), (1.5, 46.0), (2.9, 48.95)):
                                res = b.pointContainment(P(x + r, y, z))
                                log('   csk %s (%d,%d) r=%.1f z=%.2f -> %s' % (b.name, x, y, r, z, res))
            # LiPo slide path x69-181 y226-250 z15-40
            tb2 = adsk.fusion.TemporaryBRepManager.get()
            obb = adsk.core.OrientedBoundingBox3D.create(P(125, 238, 27.5), adsk.core.Vector3D.create(1, 0, 0), adsk.core.Vector3D.create(0, 1, 0), 11.2, 2.4, 2.5)
            hits = 0
            for o in root.occurrences:
                if o.name.startswith(('LiPo', 'Battery_Door')):
                    continue
                for b in bodies(o):
                    bx = b.boundingBox
                    if bx.maxPoint.x < 6.9 or bx.minPoint.x > 18.1 or -bx.minPoint.y < 22.6 or -bx.maxPoint.y > 25.0 or bx.maxPoint.z < 1.5 or bx.minPoint.z > 4.0:
                        continue
                    try:
                        cp = tb2.copy(b)
                        tb2.booleanOperation(cp, tb2.createBox(obb), adsk.fusion.BooleanTypes.IntersectionBooleanType)
                        v = cp.volume * 1000
                    except Exception as ex:
                        v = -1
                    if v != 0:
                        hits += 1
                        log('   SLIDE HIT %s/%s vol=%.2f mm3 : %s' % (o.name, b.name, v, bbs(cp) if v > 0 else ''))
            log('slide path hits=%d' % hits)
            # overall size
            def ubox(occs):
                mn = [1e9] * 3
                mx = [-1e9] * 3
                for o in occs:
                    b = o.boundingBox
                    for i, (a, c) in enumerate(((b.minPoint.x, b.maxPoint.x), (-b.maxPoint.y, -b.minPoint.y), (b.minPoint.z, b.maxPoint.z))):
                        mn[i] = min(mn[i], a * 10)
                        mx[i] = max(mx[i], c * 10)
                return 'x %.1f..%.1f (%.1f) y %.1f..%.1f (%.1f) z %.1f..%.1f (%.1f)' % (mn[0], mx[0], mx[0] - mn[0], mn[1], mx[1], mx[1] - mn[1], mn[2], mx[2], mx[2] - mn[2])
            allo = [o for o in root.occurrences if o.isLightBulbOn]
            log('SIZE all visible: ' + ubox(allo))
            log('SIZE no wheels: ' + ubox([o for o in allo if not o.name.startswith('65mm')]))

        if mode == 'closedshots':
            hidden = []
            for o in root.allOccurrences:
                if not o.isLightBulbOn:
                    hidden.append(o.fullPathName)
                    o.isLightBulbOn = True
            log('was hidden (now shown): %s' % hidden)
            hb = []
            for o in root.allOccurrences:
                for b in o.bRepBodies:
                    if not b.isLightBulbOn:
                        hb.append(o.name + '/' + b.name)
            log('hidden bodies (left as is): %s' % hb)
            for i in range(design.analyses.count):
                a = design.analyses.item(i)
                a.isLightBulbOn = False
                log('analysis %s visible=%s' % (a.name, a.isLightBulbOn))
            vp = app.activeViewport
            P3 = adsk.core.Point3D.create
            t = P3(12.5, -12.5, 4.0)
            shots = [('045_full_closed_iso_front.png', P3(12.5 + 32.0, -12.5 + 38.0, 4.0 + 26.0)),
                     ('046_full_closed_iso_rear.png', P3(12.5 - 32.0, -12.5 - 40.0, 4.0 + 24.0)),
                     ('047_full_closed_front.png', P3(12.5, -12.5 + 80.0, 4.0))]
            for (fn, e) in shots:
                cam = vp.camera
                cam.cameraType = adsk.core.CameraTypes.PerspectiveCameraType
                cam.target = t
                cam.eye = e
                cam.upVector = adsk.core.Vector3D.create(0, 0, 1)
                cam.isSmoothTransition = False
                vp.camera = cam
                vp.fit()
                vp.refresh()
                adsk.doEvents()
                ok = vp.saveAsImageFile(r'C:\Users\promm\Desktop\autoDrommate\cad\review\\' + fn, 1920, 1080)
                log('shot %s -> %s' % (fn, ok))

        if mode == 'render':
            hidden = [o.name for o in root.allOccurrences if not o.isLightBulbOn]
            log('hidden occurrences: %s' % hidden)
            for i in range(design.analyses.count):
                design.analyses.item(i).isLightBulbOn = False
            vp = app.activeViewport
            cam = vp.camera
            cam.cameraType = adsk.core.CameraTypes.PerspectiveCameraType
            cam.target = adsk.core.Point3D.create(12.5, -12.5, 4.0)
            cam.eye = adsk.core.Point3D.create(12.5 + 32.0, -12.5 + 38.0, 4.0 + 26.0)
            cam.upVector = adsk.core.Vector3D.create(0, 0, 1)
            cam.isSmoothTransition = False
            vp.camera = cam
            vp.fit()
            vp.refresh()
            opts = adsk.core.SaveImageFileOptions.create(r'C:\Users\promm\AppData\Local\Temp\render_t.png')
            opts.width = 2400
            opts.height = 1600
            opts.isAntiAliased = True
            opts.isBackgroundTransparent = True
            log('render saved=%s' % vp.saveAsImageFileWithOptions(opts))

        if mode.startswith('cshot'):
            kind = mode.split()[1]
            try:
                for i in range(design.analyses.count):
                    design.analyses.item(i).isLightBulbOn = (kind == 'restore')
            except Exception as ex:
                log('analysis toggle err %s' % ex)
            if kind != 'restore':
                vp = app.activeViewport
                cam = vp.camera
                P3 = adsk.core.Point3D.create
                t = P3(12.5, -12.5, 4.0)
                if kind == 'iso':
                    cam.cameraType = adsk.core.CameraTypes.PerspectiveCameraType
                    e = P3(12.5 + 32.0, -12.5 + 38.0, 4.0 + 26.0)
                elif kind == 'rear':
                    cam.cameraType = adsk.core.CameraTypes.PerspectiveCameraType
                    e = P3(12.5 + 30.0, -12.5 - 40.0, 4.0 + 22.0)
                elif kind == 'side':
                    cam.cameraType = adsk.core.CameraTypes.OrthographicCameraType
                    e = P3(80.0, -12.5, 4.0)
                else:
                    cam.cameraType = adsk.core.CameraTypes.PerspectiveCameraType
                    e = P3(12.5, -12.5 - 0.01, 80.0)
                cam.target = t
                cam.eye = e
                cam.upVector = adsk.core.Vector3D.create(0, 1, 0) if kind == 'top' else adsk.core.Vector3D.create(0, 0, 1)
                cam.isSmoothTransition = False
                if kind in ('iso', 'top', 'rear'):
                    vp.camera = cam
                    vp.fit()
                else:
                    cam.isFitView = False
                    cam.viewExtents = 17.0
                    vp.camera = cam
                vp.refresh()
            log('cshot %s done' % kind)

        if mode in ('imu', 'imurestore'):
            hide = ('Deck_Front', 'Deck_Rear', 'RPi5', 'Upper deck boards')
            on = (mode == 'imurestore')
            for o in root.occurrences:
                if o.name.startswith(hide):
                    o.isLightBulbOn = on
            try:
                for i in range(design.analyses.count):
                    a = design.analyses.item(i)
                    a.isLightBulbOn = on
                    log('analysis %s -> %s' % (a.name, a.isLightBulbOn))
            except Exception as ex:
                log('analysis toggle err %s' % ex)
            if mode == 'imu':
                vp = app.activeViewport
                cam = vp.camera
                cam.cameraType = adsk.core.CameraTypes.PerspectiveCameraType
                cam.target = adsk.core.Point3D.create(12.5, -11.2, 1.0)
                cam.eye = adsk.core.Point3D.create(12.5 + 6.0, -11.2 + 10.0, 1.0 + 22.0)
                cam.upVector = adsk.core.Vector3D.create(0, 0, 1)
                cam.isFitView = False
                cam.viewExtents = 9.0
                cam.isSmoothTransition = False
                vp.camera = cam
                vp.refresh()
            log('%s done' % mode)

        if mode == 'topview':
            vp = app.activeViewport
            cam = vp.camera
            cam.cameraType = adsk.core.CameraTypes.OrthographicCameraType
            cam.target = adsk.core.Point3D.create(12.5, -12.5, 5.0)
            cam.eye = adsk.core.Point3D.create(12.5, -12.5, 60.0)
            cam.upVector = adsk.core.Vector3D.create(0, 1, 0)
            cam.isSmoothTransition = False
            vp.camera = cam
            vp.fit()
            vp.refresh()
            log('camera set')

        if mode == 'leftview':
            vp = app.activeViewport
            cam = vp.camera
            cam.target = adsk.core.Point3D.create(7.0, -16.0, 4.0)
            cam.eye = adsk.core.Point3D.create(7.0 - 40.0, -16.0 + 12.0, 4.0 + 28.0)
            cam.upVector = adsk.core.Vector3D.create(0, 0, 1)
            cam.isSmoothTransition = False
            vp.camera = cam
            vp.fit()
            vp.refresh()
            log('camera set')

        if mode == 'bottomview':
            vp = app.activeViewport
            cam = vp.camera
            cam.target = adsk.core.Point3D.create(12.5, -23.0, 0.0)
            cam.eye = adsk.core.Point3D.create(12.5 + 6.0, -23.0 - 9.0, -14.0)
            cam.upVector = adsk.core.Vector3D.create(0, 1, 0)
            cam.viewExtents = 9.0
            cam.isFitView = False
            cam.isSmoothTransition = False
            vp.camera = cam
            log('camera set')

        if mode == 'caster':
            for o in root.occurrences:
                if o.name.startswith(('LiPo', 'Caster', 'Deck_Rear', 'Floor_B')):
                    log('C-OCC %s grounded=%s bbox=%s' % (o.name, o.isGrounded, bb(o)))
                    for b in bodies(o):
                        x = b.boundingBox
                        log('   body %s z %.2f..%.2f' % (b.name, x.minPoint.z * 10, x.maxPoint.z * 10))
            tl = design.timeline
            log('timeline count=%d marker=%d' % (tl.count, tl.markerPosition))
            for i in range(tl.count):
                t = tl.item(i)
                hs = t.healthState
                if hs != adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState:
                    log('TL[%d] %s health=%s msg=%s' % (i, t.name, hs, t.errorOrWarningMessage))
            for i in range(max(0, tl.count - 25), tl.count):
                t = tl.item(i)
                log('tail[%d] %s suppressed=%s' % (i, t.name, t.isSuppressed))

        if mode == 'grounddeck':
            for o in root.occurrences:
                if o.name.startswith('Deck_'):
                    o.isGrounded = True
                    log('grounded %s -> %s' % (o.name, o.isGrounded))

        if mode == 'deldeck':
            for o in [o for o in root.occurrences if o.name.startswith('Deck_')]:
                n = o.name
                o.deleteMe()
                log('deleted occurrence ' + n)
            log('remaining: ' + ', '.join(o.name for o in root.occurrences))

        if mode == 'interf':
            col = adsk.core.ObjectCollection.create()
            for o in root.occurrences:
                if o.isLightBulbOn or True:
                    col.add(o)
            ii = design.createInterferenceInput(col)
            ii.areCoincidentFacesIncluded = False
            res = design.analyzeInterference(ii)
            log('interference count=%d' % res.count)
            for r in res:
                e1, e2 = r.entityOne, r.entityTwo
                def nm(e):
                    try:
                        return '%s/%s' % (e.assemblyContext.name if e.assemblyContext else '-', e.name)
                    except Exception:
                        return str(e)
                bbx = r.interferenceBody.boundingBox
                log('  %s  X  %s  vol=%.1f mm3 box=(%.1f,%.1f,%.1f)-(%.1f,%.1f,%.1f)' % (nm(e1), nm(e2), r.interferenceBody.volume * 1000,
                    bbx.minPoint.x * 10, bbx.minPoint.y * 10, bbx.minPoint.z * 10, bbx.maxPoint.x * 10, bbx.maxPoint.y * 10, bbx.maxPoint.z * 10))

        if mode.startswith('rot'):
            deg = float(mode.split()[1])
            for j in root.asBuiltJoints:
                if j.name.startswith('Wheel_'):
                    j.jointMotion.rotationValue = math.radians(deg)
                    log('%s -> %.1f deg' % (j.name, deg))
            for o, w in info:
                log('after rot %s bbox=%s M=%s' % (o.name, bb(o), ['%.3f' % v for v in o.transform2.asArray()[:12]]))
            for o in root.occurrences:
                if '65mm' not in o.name:
                    log('chassis %s M=%s' % (o.name, ['%.2f' % v for v in o.transform2.asArray()]))
    except Exception:
        log('ERROR\n' + traceback.format_exc())
    open(os.path.join(HERE, 'result.txt'), 'w', encoding='utf8').write('\n'.join(out))
