# HELD: do not queue until Joo identifies the unsaved Fusion state seen in259.
# Preserve that state; edit ONLY the two independently verified candidates.
# Joo clarified on 2026-12-21: only hide/show parts or change the view.
import hashlib
import json
from pathlib import Path
import traceback
import adsk.core
import adsk.fusion

app=adsk.core.Application.get()
pre=json.loads(Path(RESULT_PREFIX).with_name('260_preflight_preserve_current_state.json').read_text(encoding='utf-8'))
check=json.loads(Path(RESULT_PREFIX).with_name('260_candidate_mesh_validation.json').read_text(encoding='utf-8'))
assert pre['status']=='native_candidates_exported_source_v119_unchanged' and check['status']=='passed'
for name,item in check['parts'].items():
    assert hashlib.sha256(Path(item['raw_file']).read_bytes()).hexdigest()==item['raw_sha256']==pre['candidate_exports'][name]['sha256']
    assert hashlib.sha256(Path(item['print_file']).read_bytes()).hexdigest()==item['print_sha256']
docs=[d for d in app.documents if d.dataFile and d.dataFile.name=='autoDrommate chassis v1' and d.dataFile.versionNumber==119]
assert len(docs)==1
doc=docs[0]
assert doc.dataFile.latestVersion.versionNumber==119
assert doc.isModified==pre['source_modified'], 'State changed since preflight: inspect before editing'
design=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
assert app.activeDocument and app.activeDocument.name==doc.name
camera_before=app.activeViewport.camera
TAG='deck_door_clearance_261'
assert design.attributes.itemByName('autoDrommate','n20_floor_clearance_256')
assert not design.attributes.itemByName('autoDrommate',TAG)
tl=design.timeline
assert tl.markerPosition==tl.count==pre['timeline_count']==978
start=tl.count
tbm=adsk.fusion.TemporaryBRepManager.get()
DIF=adsk.fusion.BooleanTypes.DifferenceBooleanType
INT=adsk.fusion.BooleanTypes.IntersectionBooleanType
M=lambda x,y,z:adsk.core.Point3D.create(x/10,-y/10,z/10)
V=adsk.core.Vector3D.create
changed={'Deck_Rear','Battery_Door'}


def parts():return [(o,b) for o in design.rootComponent.allOccurrences for b in o.bRepBodies if b.isSolid]
def bounds(b):
    k=b.boundingBox
    return [[round(k.minPoint.x*10,6),round(k.maxPoint.x*10,6)],
            [round(-k.maxPoint.y*10,6),round(-k.minPoint.y*10,6)],
            [round(k.minPoint.z*10,6),round(k.maxPoint.z*10,6)]]
def find(name):
    found=[(o,b) for o,b in parts() if b.name==name];assert len(found)==1,name
    o,b=found[0];assert o.transform2.isEqualTo(adsk.core.Matrix3D.create())
    return o.component,b
def snap():
    return {o.fullPathName+' | '+b.name:(bounds(b),b.volume*1000,b.faces.count,o.isLightBulbOn,b.isLightBulbOn)
            for o,b in parts() if b.name not in changed}
def op(a,b,kind):
    assert tbm.booleanOperation(a,tbm.copy(b),kind)
    return a
def box(v):
    x0,y0,z0,x1,y1,z1=v
    return tbm.createBox(adsk.core.OrientedBoundingBox3D.create(M((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),V(1,0,0),V(0,1,0),(x1-x0)/10,(y1-y0)/10,(z1-z0)/10))
def cylinder(x,y,z0,z1,d):return tbm.createCylinderOrCone(M(x,y,z0),d/20,M(x,y,z1),d/20)
def combine(name,tool,label):
    c,b=find(name)
    base=c.features.baseFeatures.add();base.name=label+' tool';base.startEdit()
    try:assert c.bRepBodies.add(tbm.copy(tool),base)
    finally:base.finishEdit()
    col=adsk.core.ObjectCollection.create()
    for t in base.bodies:col.add(t)
    settings=c.features.combineFeatures.createInput(c.bRepBodies.itemByName(name),col)
    settings.operation=adsk.fusion.FeatureOperations.CutFeatureOperation;settings.isKeepToolBodies=False
    f=c.features.combineFeatures.add(settings);f.name=label
    assert f.bodies.count==1;f.bodies.item(0).name=name


assert len(parts())==383
spec=pre['spec']
tools={'Deck_Rear':[cylinder(*spec['A_vertical_cylinder_project_mm']),box(spec['B_rail_notch_box_project_mm'])],
       'Battery_Door':[tbm.copy(find(n)[1]) for n in ['Skirt_RL','Skirt_RR']]}
expected={};styles={};originals={}
for name in changed:
    _,body=find(name)
    assert abs(body.volume*1000-pre['repairs'][name]['before_mm3'])<.001
    originals[name]=tbm.copy(body)
    occurrence=next(o for o,b in parts() if b.name==name)
    styles[name]=(body.appearance,body.material,body.isLightBulbOn,occurrence,occurrence.isLightBulbOn)
    candidate=tbm.copy(body)
    for tool in tools[name]:op(candidate,tool,DIF)
    assert candidate.lumps.count==1 and bounds(candidate)==pre['repairs'][name]['bounds_project_mm']
    assert abs(candidate.volume*1000-pre['repairs'][name]['candidate_mm3'])<.001
    expected[name]=candidate
before=snap();assert len(before)==381
report={'status':'preflight_passed','source_version':119,'planned_saved_version':120,
        'changed_parts':sorted(changed),'save_requested':False,'initial_modified_state':doc.isModified,
        'joo_unsaved_state_clarification':'Only hide/show parts or change view; preserve existing display state',
        'spec':spec,'repairs':pre['repairs']}
def write():Path(RESULT_PREFIX+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
try:
    for name in ['Deck_Rear','Battery_Door']:
        for i,tool in enumerate(tools[name],1):combine(name,tool,'261 '+name+' local clearance '+str(i))
        _,body=find(name)
        appearance,material,light,occurrence,occurrence_light=styles[name]
        body.appearance,body.material,body.isLightBulbOn=appearance,material,light
        occurrence.isLightBulbOn=occurrence_light
        assert body.lumps.count==1 and bounds(body)==pre['repairs'][name]['bounds_project_mm']
        assert abs(body.volume*1000-pre['repairs'][name]['candidate_mm3'])<.001
        delta=op(tbm.copy(body),expected[name],DIF).volume*1000+op(tbm.copy(expected[name]),body,DIF).volume*1000
        assert delta<.001
    after=snap();assert set(before)==set(after) and len(parts())==383
    for key,a in before.items():
        b=after[key];assert a[0]==b[0] and abs(a[1]-b[1])<.001 and a[2:]==b[2:],key
    _,deck=find('Deck_Rear');_,door=find('Battery_Door')
    for x,y in [(210.,182.),(205.,150.)]:assert op(tbm.copy(deck),cylinder(x,y,54.001,70.,7.),INT).volume*1000<.001
    for name in ['Skirt_RL','Skirt_RR']:assert op(tbm.copy(door),find(name)[1],INT).volume*1000<.001
    removed=op(tbm.copy(originals['Deck_Rear']),deck,DIF)
    assert op(tbm.copy(removed),box([24,119,49,226,246,54]),INT).volume*1000<.001
    assert op(tbm.copy(removed),box(spec['protected_cover_nut_bearing_region_project_mm']),INT).volume*1000<.001
    assert tl.markerPosition==tl.count==start+8
    design.attributes.add('autoDrommate',TAG,'Deck D7 head/tool access A/B; retain base, nut seat and tie slots. Door trim 0.05mm plug overlaps only; Skirts unchanged. Preflight260.')
    report.update(status='validated_before_save',unrelated_solids_unchanged=381,solid_count=383,
                  timeline_before=start,timeline_after=tl.count,head_access_native_D7_clear=True,
                  door_skirt_native_intersections_mm3=[0.,0.],base_plate_and_nut_seat_unchanged=True)
    app.activeViewport.camera=camera_before
    app.activeViewport.refresh()
    write()
    assert doc.save('Deck_Rear local screw access A/B and Battery_Door 0.05mm plug relief; preserve axes, Skirts, N20 and 381 other solids (261)')
    report['save_requested']=True;report['status']='validated_save_requested_wait_for_version_verification';write()
    print(json.dumps(report,ensure_ascii=False))
except Exception:
    report['error']=traceback.format_exc()
    if not report['save_requested']:
        try:
            attr=design.attributes.itemByName('autoDrommate',TAG)
            if attr:attr.deleteMe()
            if tl.count>start:tl.markerPosition=start;tl.deleteAllAfterMarker()
            report['rollback']='Restored pre261 geometry; retained pre-existing unsaved state; no save requested'
            app.activeViewport.camera=camera_before
        except Exception:report['rollback_error']=traceback.format_exc()
    report['status']='failed_requires_inspection_no_replay';write();raise
