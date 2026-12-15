# New job246: HW-517 actual 33x16x14 reference; keep Joo's existing tie rails.
# Measured envelope (2026-12-09), inherited z54 seating is an untested assumption.
import json
import traceback
from pathlib import Path
import adsk.core
import adsk.fusion

app=adsk.core.Application.get()
docs=[d for d in app.documents if d.dataFile and d.dataFile.name=='autoDrommate chassis v1' and d.dataFile.versionNumber==116]
if len(docs)!=1:
    raise RuntimeError('Expected unique original v116')
doc=docs[0]
design=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
TAG='hw517_real_33_16_14_246'
if design is None or doc.isModified or design.attributes.itemByName('autoDrommate',TAG):
    raise RuntimeError('Requires unmodified v116 before job246')
if not doc.activate():
    raise RuntimeError('Cannot activate original design')
root=design.rootComponent
tl=design.timeline
start=tl.markerPosition
if start!=tl.count or root.bRepBodies.count:
    raise RuntimeError('Unexpected source timeline/root bodies')
tbm=adsk.fusion.TemporaryBRepManager.get()
INT=adsk.fusion.BooleanTypes.IntersectionBooleanType
M=lambda x,y,z:adsk.core.Point3D.create(x/10,-y/10,z/10)
OLD='Brush MOSFET module 34x17x12 [seller spec, model not bought]'
NEW='Brush MOSFET HW-517 33x16x14 [Joo measured; full envelope; underside fit untested] (246)'
report={'status':'preflight','source_version':116,'measured_module_mm':[33,16,14],
        'pose_assumption':'Same centre XY and bottom z54 as old reference; underside solder/connector/tie fit not verified',
        'new_bounds_mm':[[184.7,200.7],[126.7,159.7],[54,68]],
        'retention':'Existing printed rails and tie channels; Joo decision 2026-12-12, no new M3 clamp',
        'rail_inner_x_mm':[184,201.4],'rail_inner_y_extent_mm':[126,160.4],
        'side_gap_to_x_rails_mm':0.7,'limits':'Full box clearance reference, not populated PCB details, lead sweep or load/thermal test'}

def write():
    Path(RESULT_PREFIX+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')

def bounds(b):
    k=b.boundingBox
    return [[round(k.minPoint.x*10,5),round(k.maxPoint.x*10,5)],
            [round(-k.maxPoint.y*10,5),round(-k.minPoint.y*10,5)],
            [round(k.minPoint.z*10,5),round(k.maxPoint.z*10,5)]]

def solids():
    return [(o,b) for o in root.allOccurrences for b in o.bRepBodies if b.isSolid]

def snapshot(skip):
    return {o.fullPathName+' | '+b.name:{'bounds':bounds(b),'volume':b.volume*1000,'faces':b.faces.count}
            for o,b in solids() if b.name!=skip}

def clashes(t,skip):
    out=[]
    for o,b in solids():
        if b.name==skip or not t.boundingBox.intersects(b.boundingBox):
            continue
        c=tbm.copy(t)
        if not tbm.booleanOperation(c,tbm.copy(b),INT):
            raise RuntimeError('Intersection operation failed '+b.name)
        if c.volume*1000>.5:
            out.append({'body':o.fullPathName+' / '+b.name,'mm3':c.volume*1000})
    return out

try:
    if len(solids())!=383:
        raise RuntimeError('Expected 383 solids')
    old=[(o,b) for o,b in solids() if b.name==OLD]
    if len(old)!=1:
        raise RuntimeError('Expected one old MOSFET reference')
    o,b=old[0]
    if not o.transform2.isEqualTo(adsk.core.Matrix3D.create()):
        raise RuntimeError('Transformed board component')
    if bounds(b)!=[[184.2,201.2],[126.2,160.2],[54.0,66.0]]:
        raise RuntimeError('Source module differs from original job214')
    mc=o.component
    before=snapshot(OLD)
    deck=next(b for _,b in solids() if b.name=='Deck_Rear')
    if abs(deck.volume*1000-95892.03188014516)>.1:
        raise RuntimeError('Unexpected deck geometry')
    PC=adsk.fusion.PointContainment
    checks=[]
    for x in (183,202.4):
        for y,z,want in [(133,55,True),(153,55,True),(143.2,50.1,False),(143.2,53.9,False),(143.2,56.9,False)]:
            inside=deck.pointContainment(M(x,y,z)) in (PC.PointInsidePointContainment,PC.PointOnPointContainment)
            checks.append({'xyz_mm':[x,y,z],'expected_solid':want,'pass':inside==want})
    report['rail_and_tie_slot_checks']=checks
    if not all(c['pass'] for c in checks):
        raise RuntimeError('Existing rail/slot geometry differs from plan')
    t=tbm.createBox(adsk.core.OrientedBoundingBox3D.create(M(192.7,143.2,61),
        adsk.core.Vector3D.create(1,0,0),adsk.core.Vector3D.create(0,1,0),1.6,3.3,1.4))
    hard=clashes(t,OLD)
    report.update({'preflight_clashes':hard,'unrelated_solids_checked':len(before)})
    write()
    if hard:
        raise RuntimeError('Reference does not fit: no edits/save')
    mc.features.removeFeatures.add(mc.bRepBodies.itemByName(OLD))
    bf=mc.features.baseFeatures.add()
    bf.name='246 HW-517 actual envelope 33x16x14'
    bf.startEdit()
    try:
        mc.bRepBodies.add(tbm.copy(t),bf).name=NEW
    finally:
        bf.finishEdit()
    orange=design.appearances.itemByName('AD stand-in (not a made part)')
    if orange is None:
        raise RuntimeError('Missing stand-in appearance')
    actual=mc.bRepBodies.itemByName(NEW)
    actual.appearance=orange
    if bounds(actual)!=report['new_bounds_mm'] or abs(actual.volume*1000-7392)>.01:
        raise RuntimeError('New reference geometry differs from dimensions')
    after=snapshot(NEW)
    if set(before)!=set(after):
        raise RuntimeError('Unrelated body names changed')
    for key,a in before.items():
        c=after[key]
        if a['bounds']!=c['bounds'] or a['faces']!=c['faces'] or abs(a['volume']-c['volume'])>.01:
            raise RuntimeError('Unrelated geometry changed '+key)
    hard=clashes(actual,NEW)
    if hard or len(solids())!=383:
        raise RuntimeError('Actual collision/count validation failed '+str(hard))
    design.attributes.add('autoDrommate',TAG,'Measured envelope 33x16x14; z54 inherited assumption; physical tie/underside/lead fit pending')
    report.update({'status':'validated_save_requested','actual_clashes':hard,'solid_count':383,
                   'unrelated_geometry_unchanged':True,'deck_rear_unchanged':True})
    write()
    if not doc.save('HW-517 real envelope 33x16x14; existing tie rails retained per Joo, printed geometry unchanged (246)'):
        raise RuntimeError('Save refused')
    print('Validated measured HW-517 reference; save requested. Physical underside/tie/lead tests still pending.')
except Exception:
    report['status']='failed'
    report['error']=traceback.format_exc()
    try:
        a=design.attributes.itemByName('autoDrommate',TAG)
        if a:
            a.deleteMe()
        if tl.markerPosition>start:
            tl.markerPosition=start
            tl.deleteAllAfterMarker()
        report['rollback']='source timeline restored; not saved'
    except Exception:
        report['rollback_error']=traceback.format_exc()
    write()
    raise
