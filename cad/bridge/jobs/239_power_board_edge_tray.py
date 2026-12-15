# Job 239: new work only, on saved v113; never replays jobs 236/237.
# Measured by Joo: 46 x 40 mm, total height 14 including solder (2026-12-15).
# Assumptions: PCB 1.6, underside solder 3, edge-only supports h5,
# 0.3 side clearance, 2 mm walls, 1.5 mm clear PCB perimeter, 2.5 mm ties.
import json
import math
import traceback
from pathlib import Path
import adsk.core
import adsk.fusion

TAG = 'power_board_edge_tray_239'
app = adsk.core.Application.get()
doc = app.activeDocument
design = adsk.fusion.Design.cast(app.activeProduct)
if design is None or doc.dataFile is None or doc.dataFile.name != 'autoDrommate chassis v1':
    raise RuntimeError('Requires original autoDrommate chassis v1')
if design.attributes.itemByName('autoDrommate', TAG):
    print('Job 239 already applied; no changes or save')
    raise RuntimeError('Idempotency guard: job already applied; use a read-only verification')
if doc.dataFile.versionNumber != 113 or doc.isModified:
    raise RuntimeError('Requires unmodified saved v113')
if not design.attributes.itemByName('autoDrommate', 'power_board_rear_screws'):
    raise RuntimeError('Missing original power-board mounting history')
root = design.rootComponent
tl = design.timeline
start = tl.markerPosition
if start != tl.count:
    raise RuntimeError('Timeline must be at its end')
tbm = adsk.fusion.TemporaryBRepManager.get()
UNI = adsk.fusion.BooleanTypes.UnionBooleanType
DIF = adsk.fusion.BooleanTypes.DifferenceBooleanType
INT = adsk.fusion.BooleanTypes.IntersectionBooleanType
FO = adsk.fusion.FeatureOperations
M = lambda x,y,z: adsk.core.Point3D.create(x/10, -y/10, z/10)
V = adsk.core.Vector3D.create
report = {'status':'preflight', 'source_version':113,
          'measured_mm':{'board_xy':[46,40], 'total_height_including_solder':14},
          'assumptions_mm':{'pcb_thickness':1.6,'underside_solder':3,
             'support_above_deck':5,'clearance_per_side':0.3,'wall':2,
             'bare_pcb_perimeter':1.5,'tie_width':2.5},
          'cavity_xy_mm':[46.6,40.6], 'pcb_bounds_mm':[[157,203],[166,206],[59,60.6]],
          'overall_board_envelope_z_mm':[56,70],
          'tie_slots_mm':{'centres':[[158.5,168.5],[201.5,168.5],[158.5,203.5],[201.5,203.5]],'size_xy':[3.5,2.5]},
          'limits':'No real solder distribution, connector/lead sweep, cable ties or loaded fit test represented.'}

def write_report():
    Path(RESULT_PREFIX+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')

def box(x0,y0,z0,x1,y1,z1):
    return tbm.createBox(adsk.core.OrientedBoundingBox3D.create(
        M((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),V(1,0,0),V(0,1,0),
        (x1-x0)/10,(y1-y0)/10,(z1-z0)/10))

def cyl(x,y,z0,z1,d):
    return tbm.createCylinderOrCone(M(x,y,z0),d/20,M(x,y,z1),d/20)

def boolean(target,tool,op):
    if not tbm.booleanOperation(target,tbm.copy(tool),op):
        raise RuntimeError('Temporary BRep boolean failed')
    return target

def intersection_volume(a,b):
    if not a.boundingBox.intersects(b.boundingBox):
        return 0.0
    return boolean(tbm.copy(a),b,INT).volume*1000

def bounds(b):
    k=b.boundingBox
    return [[round(k.minPoint.x*10,5),round(k.maxPoint.x*10,5)],
            [round(-k.maxPoint.y*10,5),round(-k.minPoint.y*10,5)],
            [round(k.minPoint.z*10,5),round(k.maxPoint.z*10,5)]]

def all_solids():
    for o in root.allOccurrences:
        for b in o.bRepBodies:
            if b.isSolid:
                yield o,b

def find(name):
    found=[(o,b) for o,b in all_solids() if b.name==name]
    if len(found)!=1:
        raise RuntimeError('Expected unique body: '+name)
    o,b=found[0]
    if not o.transform2.isEqualTo(adsk.core.Matrix3D.create()):
        raise RuntimeError('Nonidentity transform: '+o.fullPathName)
    return o.component,b

def snapshot(skip_names):
    return {o.fullPathName+' | '+b.name:{'bounds':bounds(b),'volume_mm3':b.volume*1000,'faces':b.faces.count}
            for o,b in all_solids() if b.name not in skip_names}

def clashes(named_solids, skip_names):
    hard=[]
    for name,t in named_solids:
        for o,b in all_solids():
            if b.name in skip_names:
                continue
            v=intersection_volume(t,b)
            if v>0.5:
                hard.append({'new':name,'existing':o.fullPathName+' / '+b.name,'mm3':round(v,5)})
    return hard

def combine(c,solid,operation,label):
    bf=c.features.baseFeatures.add()
    bf.name=label+' tool'
    bf.startEdit()
    try:
        c.bRepBodies.add(tbm.copy(solid),bf).name=label+' tool'
    finally:
        bf.finishEdit()
    tools=adsk.core.ObjectCollection.create()
    for b in bf.bodies:
        tools.add(b)
    ci=c.features.combineFeatures.createInput(c.bRepBodies.itemByName('Deck_Rear'),tools)
    ci.operation=operation
    ci.isKeepToolBodies=False
    feature=c.features.combineFeatures.add(ci)
    feature.name=label

try:
    rc,rb=find('Deck_Rear')
    _,floor=find('Floor_A')
    if abs(rb.volume*1000-93392.61426714032)>0.1 or abs(floor.volume*1000-125983.09931)>0.1:
        raise RuntimeError('Source v113 geometry differs from recovered baseline')
    mc=[o.component for o in root.occurrences if o.component.name.startswith('Upper deck boards v5e')]
    if len(mc)!=1:
        raise RuntimeError('Cannot identify board stand-in component')
    mc=mc[0]
    old_names=[b.name for b in mc.bRepBodies if
               b.name.startswith('Power board ') or ' power board @' in b.name]
    if len(old_names)!=6:
        raise RuntimeError('Expected six obsolete power-board stand-ins: '+str(old_names))
    skip=set(old_names+['Deck_Rear'])
    before=snapshot(skip)
    original=tbm.copy(rb)
    clean=tbm.copy(rb)
    for x,y in ((159,178),(201,178),(159,200),(201,200)):
        boolean(clean,cyl(x,y,54,59.5,7.2),DIF)
    removed_post_volume=(original.volume-clean.volume)*1000
    if not 640<removed_post_volume<760:
        raise RuntimeError('Unexpected old post volume: '+str(removed_post_volume))
    for x in (159,201):
        boolean(clean,cyl(x,200,50,54,3.4),UNI)
        fill=tbm.createCylinderOrCone(M(x,200,50),6.7/20,M(x,200,51.8),3.4/20)
        boolean(clean,fill,UNI)

    rails=[
        ('left wall',box(154.7,165.7,53.7,156.7,206.3,61.5)),
        ('right wall',box(203.3,165.7,53.7,205.3,206.3,61.5)),
        ('rear wall',box(154.7,206.3,53.7,205.3,208.3,61.5)),
        ('left ledge',box(156.7,165.7,53.7,158.2,206.3,59)),
        ('right ledge',box(201.8,165.7,53.7,203.3,206.3,59)),
        ('front ledge',box(156.7,165.7,53.7,203.3,167.2,59)),
        ('rear ledge',box(156.7,204.8,53.7,203.3,206.3,59)),
        ('front right stop',box(201.5,163.7,53.7,205.3,165.7,61.5))]
    # Check attachment to the actual deck, before changing any feature.
    foundations=[]
    for name,t in rails:
        k=bounds(t)
        f=box(k[0][0],k[1][0],53.5,k[0][1],k[1][1],53.9)
        fraction=intersection_volume(f,clean)/(f.volume*1000)
        foundations.append({'rail':name,'deck_coverage':fraction})
        if fraction<0.98:
            raise RuntimeError('Insufficient foundation: '+name+' '+str(fraction))
    final=tbm.copy(clean)
    for _,t in rails:
        boolean(final,t,UNI)
    for x in (158.5,201.5):
        for y in (168.5,203.5):
            boolean(final,box(x-1.75,y-1.25,49.5,x+1.75,y+1.25,62),DIF)
    if final.lumps.count!=1:
        raise RuntimeError('Tray must remain integral with one Deck_Rear solid')
    added=boolean(tbm.copy(final),original,DIF)
    removed=boolean(tbm.copy(original),final,DIF)
    report.update({'added_material_mm3':added.volume*1000,'removed_material_mm3':removed.volume*1000})
    if added.volume*1000<=0 or removed.volume*1000<=0:
        raise RuntimeError('Both addition and removal expected for replacement cradle')
    dummies=[
        ('Power board PCB 46x40x1.6 [Joo XY; thickness assumed] tray 239',box(157,166,59,203,206,60.6)),
        ('Power board upper envelope [total h14 incl solder Joo; allocation assumed] tray 239',box(157,166,60.6,203,206,70)),
        ('Power board underside solder envelope 3mm [assumed; inset 1.5] tray 239',box(158.5,167.5,56,201.5,204.5,59))]
    hard=clashes([('new tray material',added)]+dummies,skip)
    for name,t in dummies:
        v=intersection_volume(t,final)
        if v>0.5:
            hard.append({'new':name,'existing':'finished Deck_Rear','mm3':v})
    report.update({'removed_old_post_mm3':removed_post_volume,
          'foundations':foundations,'preflight_clashes':hard,
          'old_standins_removed':old_names,'before_deck_volume_mm3':original.volume*1000,
          'expected_deck_volume_mm3':final.volume*1000,
          'added_material_mm3':added.volume*1000,'removed_material_mm3':removed.volume*1000,
          'unrelated_solids_checked':len(before)})
    write_report()
    print('preflight',json.dumps(report,ensure_ascii=False))
    if hard:
        raise RuntimeError('Preflight collision: no CAD edits or save')

    # Only now alter the live design. Keep the established Deck_Rear body/history.
    combine(rc,removed,FO.CutFeatureOperation,'239 remove old PCB posts and cut tie slots')
    combine(rc,added,FO.JoinFeatureOperation,'239 integral power board edge tray and filled old holes')
    for name in old_names:
        b=mc.bRepBodies.itemByName(name)
        if b is None:
            raise RuntimeError('Old dummy missing during removal: '+name)
        mc.features.removeFeatures.add(b)
    bf=mc.features.baseFeatures.add()
    bf.name='239 measured power board and assumed clearance envelopes'
    bf.startEdit()
    try:
        for name,t in dummies:
            mc.bRepBodies.add(tbm.copy(t),bf).name=name
    finally:
        bf.finishEdit()
    orange=design.appearances.itemByName('AD stand-in (not a made part)')
    if orange is None:
        raise RuntimeError('Stand-in appearance missing')
    for b in bf.bodies:
        b.appearance=orange
    _,actual=find('Deck_Rear')
    if actual.lumps.count!=1 or abs(actual.volume*1000-final.volume*1000)>0.1:
        raise RuntimeError('Actual tray differs from preflight')
    delta=boolean(tbm.copy(actual),final,DIF).volume*1000+boolean(tbm.copy(final),actual,DIF).volume*1000
    if delta>0.1:
        raise RuntimeError('Actual shape differs from preflight')
    after=snapshot(skip|{name for name,_ in dummies})
    if set(before)!=set(after):
        raise RuntimeError('Unrelated solid names changed')
    for key,a in before.items():
        b=after[key]
        if a['bounds']!=b['bounds'] or a['faces']!=b['faces'] or abs(a['volume_mm3']-b['volume_mm3'])>0.01:
            raise RuntimeError('Unrelated geometry changed: '+key)
    actual_hard=clashes([('actual added tray material',added)]+dummies,
                        {'Deck_Rear'}|{name for name,_ in dummies})
    if actual_hard:
        raise RuntimeError('Actual interference: '+str(actual_hard))
    design.attributes.add('autoDrommate',TAG,json.dumps(report['assumptions_mm']))
    report.update({'status':'validated_save_requested','actual_deck_volume_mm3':actual.volume*1000,
                   'actual_lumps':actual.lumps.count,'actual_shape_delta_mm3':delta,
                   'actual_clashes':actual_hard,'unrelated_geometry_unchanged':True,
                   'solid_count':sum(1 for _ in all_solids())})
    write_report()
    if not doc.save('Power board: measured 46x40 h14 incl solder; integral edge tray + two ties, no PCB holes (239)'):
        raise RuntimeError('Fusion refused save request')
    print('VALIDATED; cloud save requested. Verify resulting version separately (do not replay).')
except Exception:
    report['status']='failed'
    report['error']=traceback.format_exc()
    try:
        attr=design.attributes.itemByName('autoDrommate',TAG)
        if attr:
            attr.deleteMe()
        if tl.markerPosition>start:
            tl.markerPosition=start
            tl.deleteAllAfterMarker()
            report['rollback']='timeline restored; not saved'
        else:
            report['rollback']='no timeline edits'
    except Exception:
        report['rollback_error']=traceback.format_exc()
    write_report()
    raise
