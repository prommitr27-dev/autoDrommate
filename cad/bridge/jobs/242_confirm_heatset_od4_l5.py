# New job 242: confirmed M3 thread / OD4 / L5 references only.
# Printed pilot holes remain provisional; do not guess a heat-set fit or replay old jobs.
import json
import traceback
from pathlib import Path
import adsk.core
import adsk.fusion

TAG='heatset_M3_OD4_L5_242'
app=adsk.core.Application.get()
doc=app.activeDocument
design=adsk.fusion.Design.cast(app.activeProduct)
if design is None or doc.dataFile is None or doc.dataFile.name!='autoDrommate chassis v1':
    raise RuntimeError('Original design must be active')
if doc.dataFile.versionNumber!=114 or design.attributes.itemByName('autoDrommate',TAG):
    raise RuntimeError('Requires v114 without job242; do not replay')
root=design.rootComponent
tl=design.timeline
start=tl.markerPosition
if start!=963 or start!=tl.count:
    raise RuntimeError('Unexpected source timeline; inspect instead of overwriting work')
if root.bRepBodies.count:
    raise RuntimeError('Unexpected root bodies')
tbm=adsk.fusion.TemporaryBRepManager.get()
INT=adsk.fusion.BooleanTypes.IntersectionBooleanType
DIF=adsk.fusion.BooleanTypes.DifferenceBooleanType
M=lambda x,y,z:adsk.core.Point3D.create(x/10,-y/10,z/10)
report={'status':'preflight','source_version':114,'source_modified':doc.isModified,
        'confirmed_mm':{'thread':'M3','outside_diameter':4,'length':5},
        'pilot_status':'UNCHANGED D4: no PETG coupon/manufacturer fit verified',
        'model_approximation':'Smooth OD4 ring, nominal D3 thread envelope; knurl/minor diameter/thread/chamfer not modeled',
        'power_board_user_approx_mm':{'underside_solder':3,'two_edges_along_46mm_side':[2.5,2],
                                    'edge_axis':'not assigned by user','under_solder_gap_from_support5':2}}
vis_before={o.fullPathName:o.isLightBulbOn for o in root.allOccurrences}

def write():
    Path(RESULT_PREFIX+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')

def bounds(b):
    k=b.boundingBox
    return [[round(k.minPoint.x*10,5),round(k.maxPoint.x*10,5)],
            [round(-k.maxPoint.y*10,5),round(-k.minPoint.y*10,5)],
            [round(k.minPoint.z*10,5),round(k.maxPoint.z*10,5)]]

def solids():
    return [(o,b) for o in root.allOccurrences for b in o.bRepBodies if b.isSolid]

def snap(skip):
    return {o.fullPathName+' | '+b.name:{'bounds':bounds(b),'volume':b.volume*1000,'faces':b.faces.count}
            for o,b in solids() if b.name not in skip}

def cylinder(x,y,z0,z1,d):
    return tbm.createCylinderOrCone(M(x,y,z0),d/20,M(x,y,z1),d/20)

def ring(x,y,z0,z1):
    t=cylinder(x,y,z0,z1,4)
    if not tbm.booleanOperation(t,cylinder(x,y,z0-.1,z1+.1,3),DIF):
        raise RuntimeError('Cannot model insert ring')
    return t

def clashes(named,skip):
    out=[]
    for name,t in named:
        for o,b in solids():
            if b.name in skip or not t.boundingBox.intersects(b.boundingBox):
                continue
            c=tbm.copy(t)
            if not tbm.booleanOperation(c,tbm.copy(b),INT):
                raise RuntimeError('Interference boolean failed '+b.name)
            if c.volume*1000>.5:
                out.append({'insert':name,'body':o.fullPathName+' / '+b.name,'mm3':c.volume*1000})
    return out

try:
    allb=solids()
    if len(allb)!=381:
        raise RuntimeError('Expected 381 source solids')
    old=[]
    for name,x in (('heat-set M3 @x41',41),('heat-set M3 @x209',209)):
        found=[(o,b) for o,b in allb if b.name==name]
        if len(found)!=1:
            raise RuntimeError('Expected one old insert '+name)
        o,b=found[0]
        if not o.transform2.isEqualTo(adsk.core.Matrix3D.create()):
            raise RuntimeError('Transformed insert component')
        if bounds(b)!=[[x-2.3,x+2.3],[62.7,67.3],[0.0,4.0]]:
            raise RuntimeError('Old insert dimensions changed')
        old.append((o.component,name))
    old_names={n for _,n in old}
    before=snap(old_names)
    audit=json.loads(Path(RESULT_PREFIX).with_name('241_probe_heatset_mounts.json').read_text(encoding='utf-8'))
    for h in audit['heatset_seats']:
        b=next(b for _,b in allb if b.name==h['body'])
        if abs(b.volume*1000-h['body_volume_mm3'])>.01:
            raise RuntimeError('Printed body changed since audit241')
    mounts=[('debris tray left',41,65,0,5),('debris tray right',209,65,0,5),
            ('caster left',106.25,230,5,10),('caster right',143.75,230,5,10)]
    new=[('heat-set M3 OD4 L5 [Joo; thread/knurl schematic] '+label+' (242)',ring(x,y,z0,z1))
         for label,x,y,z0,z1 in mounts]
    hard=clashes(new,old_names)
    report.update({'preflight_clashes':hard,'unrelated_solids_checked':len(before),
                   'new_inserts':[{'name':n,'bounds_mm':bounds(t)} for n,t in new],
                   'nominal_screw_fit':{'tray':{'shank':8,'tab':3,'engagement':5,'insert_length':5},
                                        'caster':{'shank':6,'flange':1,'engagement':5,'insert_length':5,'blind_depth':6,'bottom_gap':1}}})
    if hard:
        raise RuntimeError('Interference: do not modify or save')

    # Undo the prior display-only isolate using Fusion's native command if available.
    # Discover its real command ID; never guess an ID or replay a modeling job.
    commands=[c for c in app.userInterface.commandDefinitions if 'isolat' in c.name.lower()]
    report['isolate_commands']=[{'id':c.id,'name':c.name} for c in commands]
    # This ID was returned by the first preflight; Sim/Iron/Publisher also expose
    # commands named Unisolate, so select the verified Design command explicitly.
    undo_isolate=[c for c in commands if c.id=='UnisolateAllCmd']
    if len(undo_isolate)!=1:
        raise RuntimeError('Unisolate command not uniquely available; no CAD edits made')
    if not undo_isolate[0].execute():
        raise RuntimeError('Cannot restore assembly display before save')
    for _ in range(3):
        adsk.doEvents()
    report['unisolate_executed']=True

    for c,name in old:
        c.features.removeFeatures.add(c.bRepBodies.itemByName(name))
    occ=root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    c=occ.component
    c.name='Heat-set inserts M3 OD4 L5 (Joo confirmed 2026-12-15)'
    bf=c.features.baseFeatures.add()
    bf.name='242 four confirmed insert references; pilots provisional'
    bf.startEdit()
    try:
        for name,t in new:
            c.bRepBodies.add(tbm.copy(t),bf).name=name
    finally:
        bf.finishEdit()
    orange=design.appearances.itemByName('AD stand-in (not a made part)')
    if orange is None:
        raise RuntimeError('Missing stand-in appearance')
    for b in bf.bodies:
        b.appearance=orange
    occ.isGrounded=True
    actual=[b for b in c.bRepBodies if b.isSolid]
    if len(actual)!=4 or len(solids())!=383:
        raise RuntimeError('Unexpected final insert/solid count')
    for b,(_,t) in zip(actual,new):
        if bounds(b)!=bounds(t) or abs(b.volume-t.volume)*1000>.01:
            raise RuntimeError('Actual reference differs from plan')
    after=snap({name for name,_ in new})
    if set(after)!=set(before):
        raise RuntimeError('Unrelated bodies changed')
    for key,a in before.items():
        b=after[key]
        if a['bounds']!=b['bounds'] or a['faces']!=b['faces'] or abs(a['volume']-b['volume'])>.01:
            raise RuntimeError('Unrelated geometry changed '+key)
    hard=clashes(new,{name for name,_ in new})
    if hard:
        raise RuntimeError('Actual interference '+str(hard))
    design.attributes.add('autoDrommate',TAG,json.dumps(report['confirmed_mm']))
    design.attributes.add('autoDrommate','power_board_user_measurements_2026_12_15',json.dumps(report['power_board_user_approx_mm']))
    report.update({'status':'validated_save_requested','actual_clashes':hard,'solid_count':383,
                   'unrelated_geometry_unchanged':True,'printed_pilot_holes_unchanged':True})
    write()
    if not doc.save('M3 insert references: confirmed OD4 L5 at tray/caster (4 total); printed pilot holes still await PETG coupon (242)'):
        raise RuntimeError('Save request refused')
    print('Geometry validated; save requested. No printed pilot hole changed; verify saved version separately.')
except Exception:
    report['status']='failed'
    report['error']=traceback.format_exc()
    try:
        for key in (TAG,'power_board_user_measurements_2026_12_15'):
            attr=design.attributes.itemByName('autoDrommate',key)
            if attr:
                attr.deleteMe()
        if tl.markerPosition>start:
            tl.markerPosition=start
            tl.deleteAllAfterMarker()
        for o in root.allOccurrences:
            if o.fullPathName in vis_before:
                o.isLightBulbOn=vis_before[o.fullPathName]
        report['rollback']='timeline/display restored; not saved'
    except Exception:
        report['rollback_error']=traceback.format_exc()
    write()
    raise
