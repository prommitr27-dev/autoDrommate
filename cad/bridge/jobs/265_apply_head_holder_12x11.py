# Apply validated holder socket + measured head stand-in; Adapter stays untouched.
import hashlib
import json
from pathlib import Path
import traceback
import adsk.core
import adsk.fusion
app=adsk.core.Application.get()
pre=json.loads(Path(RESULT_PREFIX).with_name('263_preflight_head_holder_12x11.json').read_text(encoding='utf-8'))
check=json.loads(Path(RESULT_PREFIX).with_name('263_holder_mesh_validation.json').read_text(encoding='utf-8'))
assert pre['status']=='holder_candidate_exported_source_v120_unchanged' and check['status']=='passed'
assert hashlib.sha256(Path(check['raw_file']).read_bytes()).hexdigest()==check['raw_sha256']==pre['candidate_exports']['Brush_Head_Holder']['sha256']
assert hashlib.sha256(Path(check['print_file']).read_bytes()).hexdigest()==check['print_sha256']
docs=[d for d in app.documents if d.dataFile and d.dataFile.name=='autoDrommate chassis v1' and d.dataFile.versionNumber==120]
assert len(docs)==1
doc=docs[0];assert doc.dataFile.latestVersion.versionNumber==120 and doc.isModified==pre['source_modified']
design=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
TAG='head_holder_12x11_265';assert not design.attributes.itemByName('autoDrommate',TAG)
tl=design.timeline;assert tl.count==tl.markerPosition==986;start=tl.count
assert app.activeDocument and app.activeDocument.name==doc.name
camera=app.activeViewport.camera
tbm=adsk.fusion.TemporaryBRepManager.get();DIF=adsk.fusion.BooleanTypes.DifferenceBooleanType
UNI=adsk.fusion.BooleanTypes.UnionBooleanType;INT=adsk.fusion.BooleanTypes.IntersectionBooleanType
M=lambda x,y,z:adsk.core.Point3D.create(x/10,-y/10,z/10);V=adsk.core.Vector3D.create
holder_name='Brush_Head_Holder';old_head_name=pre['head_dummy']['old_name'];new_head_name=pre['head_dummy']['new_name']
skip={holder_name,old_head_name,new_head_name}
def parts():return [(o,b) for o in design.rootComponent.allOccurrences for b in o.bRepBodies if b.isSolid]
def bounds(b):
    k=b.boundingBox
    return [[round(k.minPoint.x*10,6),round(k.maxPoint.x*10,6)],
            [round(-k.maxPoint.y*10,6),round(-k.minPoint.y*10,6)],
            [round(k.minPoint.z*10,6),round(k.maxPoint.z*10,6)]]
def find(name):
    found=[(o,b) for o,b in parts() if b.name==name];assert len(found)==1,name
    o,b=found[0];assert o.transform2.isEqualTo(adsk.core.Matrix3D.create());return o,b
def snap():return {o.fullPathName+' | '+b.name:(bounds(b),b.volume*1000,b.faces.count,o.isLightBulbOn,b.isLightBulbOn) for o,b in parts() if b.name not in skip}
def op(a,b,kind):assert tbm.booleanOperation(a,tbm.copy(b),kind);return a
def box(v):
    x0,y0,z0,x1,y1,z1=v
    return tbm.createBox(adsk.core.OrientedBoundingBox3D.create(M((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),V(1,0,0),V(0,1,0),(x1-x0)/10,(y1-y0)/10,(z1-z0)/10))
def combine(name,tool,operation,new_name,label):
    o,body=find(name);c=o.component
    style=(body.appearance,body.material,body.isLightBulbOn,o.isLightBulbOn)
    bf=c.features.baseFeatures.add();bf.name=label+' tool';bf.startEdit()
    try:assert c.bRepBodies.add(tbm.copy(tool),bf)
    finally:bf.finishEdit()
    tools=adsk.core.ObjectCollection.create()
    for b in bf.bodies:tools.add(b)
    assert tools.count==1
    settings=c.features.combineFeatures.createInput(c.bRepBodies.itemByName(name),tools)
    settings.operation=operation;settings.isKeepToolBodies=False
    f=c.features.combineFeatures.add(settings);f.name=label;assert f.bodies.count==1
    result=f.bodies.item(0);result.name=new_name
    result.appearance,result.material,result.isLightBulbOn=style[:3];o.isLightBulbOn=style[3]
    return result
assert len(parts())==383
before=snap();assert len(before)==381
spec=pre['spec'];_,holder=find(holder_name);_,old_head=find(old_head_name)
assert abs(holder.volume*1000-pre['holder']['before_mm3'])<.001
assert abs(old_head.volume*1000-pre['head_dummy']['before_mm3'])<.001
filler=op(box(spec['outer_fill_box_project_mm']),box(spec['inner_socket_tool_project_mm']),DIF)
expected_holder=op(tbm.copy(holder),filler,UNI)
expected_head=box(spec['new_head_box_project_mm'])
head_cut=op(tbm.copy(old_head),expected_head,DIF)
report={'status':'preflight_passed','source_version':120,'planned_saved_version':121,'save_requested':False,
        'print_scope':'Holder1 only; reuse Joo old Adapter, new Adapter0','spec':spec,
        'holder':pre['holder'],'head_dummy':pre['head_dummy']}
def write():Path(RESULT_PREFIX+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
try:
    combine(holder_name,filler,adsk.fusion.FeatureOperations.JoinFeatureOperation,holder_name,'265 holder socket12.2x11.2 for measured12x11 head')
    combine(old_head_name,head_cut,adsk.fusion.FeatureOperations.CutFeatureOperation,new_head_name,'265 measured head stand-in12x11 keep axis and length')
    _,actual_holder=find(holder_name);_,actual_head=find(new_head_name)
    for actual,expected in [(actual_holder,expected_holder),(actual_head,expected_head)]:
        assert actual.lumps.count==1 and bounds(actual)==bounds(expected)
        delta=op(tbm.copy(actual),expected,DIF).volume*1000+op(tbm.copy(expected),actual,DIF).volume*1000
        assert delta<.001
    assert op(tbm.copy(actual_holder),actual_head,INT).volume*1000<.001
    after=snap();assert len(parts())==383 and set(before)==set(after)
    for key,a in before.items():
        b=after[key];assert a[0]==b[0] and abs(a[1]-b[1])<.001 and a[2:]==b[2:],key
    assert tl.count==tl.markerPosition==start+4
    design.attributes.add('autoDrommate',TAG,'Measured head12x11; holder12.2x11.2 trial0.1/side, depth10.5/axes/mounts retained. Adapter reused old; untouched.')
    app.activeViewport.camera=camera;app.activeViewport.refresh()
    report.update(status='validated_before_save',unrelated_solids_unchanged=381,total_solids=383,
                  timeline_before=start,timeline_after=tl.count,measured_head_intersection_mm3=0.,
                  adapter_and_motor_holder_unchanged=True,display_state_preserved=True)
    write()
    assert doc.save('Head holder socket12.2x11.2 for Joo measured12x11 head; preserve mounts/axis, reuse old Adapter; print holder only (265)')
    report.update(save_requested=True,status='validated_save_requested_wait_for_version_verification');write()
    print(json.dumps(report,ensure_ascii=False))
except Exception:
    report['error']=traceback.format_exc()
    if not report['save_requested']:
        try:
            attr=design.attributes.itemByName('autoDrommate',TAG)
            if attr:attr.deleteMe()
            if tl.count>start:tl.markerPosition=start;tl.deleteAllAfterMarker()
            app.activeViewport.camera=camera
            report['rollback']='Restored pre265 geometry; no save requested'
        except Exception:report['rollback_error']=traceback.format_exc()
    report['status']='failed_requires_inspection_no_replay';write();raise
